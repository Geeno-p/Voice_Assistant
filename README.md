# 🎤 Voice Agentic AI Assistant - MVP

A voice-enabled AI assistant that processes voice input and provides intelligent responses using Google's Gemini AI.

## ✨ Features (MVP Ready!)

✅ **Voice Input** - Record via microphone or upload audio files  
✅ **Speech-to-Text** - Google Speech Recognition API  
✅ **AI Responses** - Powered by Gemini Pro  
✅ **Voice Output** - Text-to-speech synthesis  
✅ **Conversation History** - CSV storage with retrieval  
✅ **Web Interface** - Clean Streamlit UI  

## 🚀 Quick Start (2 minutes)

### 1. Install
```bash
pip install -r requirements.txt
```

### 2. Set API Key
```bash
export GEMINI_API_KEY='your-gemini-api-key'
```

Get your key: https://makersuite.google.com/app/apikey

### 3. Run
```bash
python run_mvp.py
```

Or directly:
```bash
streamlit run web_app.py
```

### 4. Test
```bash
python test_mvp.py
```

## 🎬 Demo Flow

1. Open http://localhost:8501
2. Click "Record" button
3. Speak for 5 seconds
4. See transcription → AI response → Voice output
5. Check history tab

## 📁 Project Structure

```
voice_assistant/
├── core/
│   ├── models.py          # Data models
│   └── exceptions.py      # Custom exceptions
├── modules/
│   ├── voice_input_module.py       # Audio capture
│   ├── speech_recognition_module.py # Speech-to-text
│   ├── ai_engine.py                # Gemini integration
│   ├── voice_synthesis.py          # Text-to-speech
│   └── data_manager.py             # CSV storage
└── config.py              # Configuration

web_app.py                 # Streamlit UI
run_mvp.py                 # Quick launcher
test_mvp.py                # Component tests
```

## 📚 Documentation

- **QUICK_START.md** - Setup guide
- **MVP_STATUS.md** - Feature status & demo script
- **PROJECT_STATUS.md** - Development progress

## 🔧 Requirements

- Python 3.8+
- Microphone (optional - can upload files)
- Internet connection (for Gemini API)
- GEMINI_API_KEY

## ⚠️ Troubleshooting

**No microphone?** Upload audio files instead

**API errors?** Check GEMINI_API_KEY is set correctly

**Audio issues?** Install PyAudio:
- Mac: `brew install portaudio`
- Linux: `sudo apt-get install portaudio19-dev`
- Windows: `pip install pipwin && pipwin install pyaudio`

## 🎯 MVP Complete!

All core features working and ready to demo. See MVP_STATUS.md for details.

## 📄 License

MIT
