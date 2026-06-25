# Voice Agent with STT Confidence Awareness

A real-time voice agent built with LiveKit that adjusts its responses based on Deepgram's speech recognition confidence scores.

## Pipeline

```
User Speech → STT (Deepgram) → Confidence Extraction → LLM (Gemini) → TTS (ElevenLabs) → User
```

## How STT Confidence is Passed to the LLM

The agent subclasses `Agent` and overrides two nodes:

1. **`stt_node`** — intercepts every `SpeechEvent` from Deepgram and saves the confidence score from the final transcript:
   ```python
   self._last_confidence = event.alternatives[0].confidence
   ```

2. **`on_user_turn_completed`** — modifies the user's message before it reaches the LLM, injecting the confidence score as context:
   ```
   User said: "I need help with my order"
   STT confidence: 0.42
   ```

The LLM then uses this information to decide how to respond based on its instructions.

## Agent Behavior

| Confidence | Behavior |
|---|---|
| > 0.8 | Responds normally |
| 0.6 – 0.8 | Responds but flags uncertainty — "I think I understood you, but I'm not entirely sure. Did you mean...?" |
| < 0.6 | Asks the user to repeat or clarify |

## Requirements

- Python 3.9+
- A LiveKit Cloud account (free tier is sufficient)
- API keys for Deepgram, ElevenLabs, and Google Gemini (all have free tiers)

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure API keys

Copy the example env file and fill in your values:

```bash
cp .env.example .env
```

Edit `.env` in the project root:

```env
LIVEKIT_URL=wss://your-project.livekit.cloud
LIVEKIT_API_KEY=your_api_key
LIVEKIT_API_SECRET=your_api_secret
GOOGLE_API_KEY=your_google_key
DEEPGRAM_API_KEY=your_deepgram_key
ELEVEN_API_KEY=your_elevenlabs_key
```

#### Where to get each key:

- **LiveKit** — [cloud.livekit.io](https://cloud.livekit.io) → create a free project → **Settings → Keys**
- **Google Gemini** — [aistudio.google.com](https://aistudio.google.com) → Get API key (free tier available)
- **Deepgram** — [console.deepgram.com](https://console.deepgram.com) → create a free account → **getAPI key**
- **ElevenLabs** — [elevenlabs.io](https://elevenlabs.io) → create a free account → **Developer → API Key**

### 3. Run the agent

```bash
python main.py dev
```

You should see:
```
registered worker {"url": "wss://your-project.livekit.cloud", ...}
```

### 4. Test it

Go to [agents-playground.livekit.io](https://agents-playground.livekit.io), connect to your project, and start talking.

## Example Interactions

**High confidence (clear speech):**
```
User:  "Well, just tell me the weather, please."
Agent: "I'd be happy to help! Could you tell me which city? (Confidence: 0.99)"
```

**Medium confidence (partially unclear speech):**
```
User:  "Here's great breed of the basement union." (spoken unclearly)
Agent: "I think I understood you, but I'm not entirely sure. Did you mean to say 'That's great, but what about the next few days?' or were you referring to something else entirely? Could you please clarify? (Confidence: 0.62)"
```

**Low confidence (mumbled/unclear speech):**
```
User:  "No. I asked the mother in Worth home." (spoken unclearly)
Agent: "Sorry, I may have misunderstood you. Could you please repeat that? I want to make sure I'm giving you the right information. (Confidence: 0.00)"
```

## Proof

![High confidence interaction](screenshots/screenshot1.png)

![Low confidence interaction](screenshots/screenshot2.png)

![Middle confidence interaction](screenshots/screenshot3.png)
