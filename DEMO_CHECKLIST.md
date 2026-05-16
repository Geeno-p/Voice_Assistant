# ✅ Demo Checklist - 5 Minutes Before Demo

## Pre-Demo Setup (Do Once)

### 1. Install Dependencies (2 min)
```bash
pip install -r requirements.txt
```

### 2. Set API Key
```bash
export GEMINI_API_KEY='your-key-here'
```

Or create `.env`:
```
GEMINI_API_KEY=your-key-here
```

### 3. Test Components (30 sec)
```bash
python test_mvp.py
```

Should see all ✅ green checkmarks.

### 4. Start App (10 sec)
```bash
python run_mvp.py
```

Opens at: http://localhost:8501

## Demo Script (30 seconds)

### Opening (5 sec)
"This is a voice AI assistant with complete speech pipeline."

### Demo 1: Voice Recording (10 sec)
1. Click "Record" button
2. Say: "Hello, what can you help me with?"
3. Show transcription appearing
4. Show AI response
5. Hear voice output

### Demo 2: File Upload (10 sec)
1. Upload sample audio file
2. Click "Process"
3. Show same pipeline

### Demo 3: History (5 sec)
1. Switch to "History" tab
2. Show saved conversations

### Closing (5 sec)
"Complete pipeline: voice → text → AI → voice, with history."

## Backup Plan

**If microphone fails:**
- Use file upload instead
- Have sample audio ready

**If API fails:**
- Show error handling
- Explain fallback system

**If voice output fails:**
- Show text response works
- Explain TTS is optional

## Quick Fixes

**Port already in use:**
```bash
streamlit run web_app.py --server.port 8502
```

**API key not working:**
```bash
echo $GEMINI_API_KEY  # Verify it's set
```

**Import errors:**
```bash
pip install -r requirements.txt --force-reinstall
```

## What to Highlight

✨ **Real-time processing** - Fast response
✨ **Complete pipeline** - Voice in → Voice out
✨ **AI integration** - Gemini Pro
✨ **Data persistence** - History saved
✨ **Clean UI** - Easy to use

## Timing

- Setup: 2 minutes
- Demo: 30 seconds
- Q&A: 2 minutes
- **Total: ~5 minutes**

## Success Criteria

✅ App starts without errors
✅ Can record or upload audio
✅ Transcription works
✅ AI responds
✅ Voice output plays
✅ History saves

## Emergency Contact

If something breaks:
1. Check logs in terminal
2. Restart app: Ctrl+C, then `python run_mvp.py`
3. Check API key is set
4. Verify internet connection

---

**🎉 You're ready! Good luck with the demo!**
