# 🚀 Quick Start - MVP

## Setup (2 minutes)

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Set API key:**
```bash
export GEMINI_API_KEY='your-gemini-api-key-here'
```

Or create `.env` file:
```
GEMINI_API_KEY=your-key-here
```

3. **Run:**
```bash
python run_mvp.py
```

Or directly:
```bash
streamlit run web_app.py
```

## What Works (MVP)

✅ Voice recording (5-10 seconds)
✅ Audio file upload (WAV, MP3, FLAC)
✅ Speech-to-text (Google Speech Recognition)
✅ AI responses (Gemini)
✅ Text-to-speech output
✅ Conversation history (CSV)

## Quick Test

1. Click "Record" button
2. Speak for 5 seconds
3. Wait for transcription
4. AI responds with voice

## Troubleshooting

**No microphone?**
- Upload audio file instead

**API key error?**
- Check GEMINI_API_KEY is set
- Get key from: https://makersuite.google.com/app/apikey

**Audio issues?**
- Install PyAudio: `pip install pyaudio`
- On Mac: `brew install portaudio`
- On Linux: `sudo apt-get install portaudio19-dev`

## Files

- `web_app.py` - Streamlit UI
- `voice_assistant/modules/` - Core modules
- `data/conversations/` - Saved conversations
