from typing import AsyncIterable

from dotenv import load_dotenv

from livekit import rtc
from livekit.agents import (
    Agent,
    AgentServer,
    AgentSession,
    JobContext,
    cli,
    inference,
    stt,
    ModelSettings,
    ChatContext,
    ChatMessage,
    StopResponse,
)

load_dotenv()

server = AgentServer()

INSTRUCTIONS = (
    "You are a friendly voice assistant."
    "You always include the confidence level in your response. "
    "Use the STT confidence score provided to adjust your response:\n"
    "- Confidence > 0.8: respond normally.\n"
    "- Confidence between 0.6 and 0.8: respond but flag uncertainty, e.g. "
    "'I think I understood you, but I'm not entirely sure. "
    "Did you mean ...? (Confidence: X)'\n"
    "- Confidence < 0.6: ask the user to repeat or clarify, e.g. "
    "'Sorry, I may have misunderstood you. "
    "Could you please repeat that? (Confidence: X)'"
)


class ConfidenceAwareAgent(Agent):
    def __init__(self):
        self._last_confidence = 1.0
        super().__init__(instructions=INSTRUCTIONS)

    async def stt_node(
        self,
        audio: AsyncIterable[rtc.AudioFrame],
        model_settings: ModelSettings,
    ) -> AsyncIterable[stt.SpeechEvent] | None:
        async for event in Agent.default.stt_node(self, audio, model_settings):
            if (
                event.type == stt.SpeechEventType.FINAL_TRANSCRIPT
                and event.alternatives
            ):
                self._last_confidence = event.alternatives[0].confidence
            yield event

    async def on_user_turn_completed(
        self, turn_ctx: ChatContext, new_message: ChatMessage
    ) -> None:
        if not new_message.text_content:
            raise StopResponse()
        new_message.content = [
            f"User said: \"{new_message.text_content}\"\n"
            f"STT confidence: {self._last_confidence:.2f}"
        ]


@server.rtc_session()
async def entrypoint(ctx: JobContext):
    session = AgentSession(
        vad=inference.VAD(),
        stt=inference.STT("deepgram/nova-3", language="multi"),
        llm=inference.LLM("gemini-3-flash-preview"),
        tts=inference.TTS(
            "elevenlabs/eleven_turbo_v2_5",
            voice="Xb7hH8MSUJpSbSDYk0k2",
        ),
    )

    agent = ConfidenceAwareAgent()

    await session.start(agent=agent, room=ctx.room)
    await session.generate_reply(
        instructions="greet the user and ask about their day"
    )


if __name__ == "__main__":
    cli.run_app(server)
