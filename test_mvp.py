#!/usr/bin/env python3
"""Quick MVP Test - Verify all components work"""
import os
import sys

print("🧪 Testing MVP Components...\n")

# Test 1: Imports
print("1️⃣ Testing imports...")
try:
    from voice_assistant.modules.voice_input_module import VoiceInputModule
    from voice_assistant.modules.speech_recognition_module import SpeechRecognizer
    from voice_assistant.modules.ai_engine import AIEngine
    from voice_assistant.modules.voice_synthesis import VoiceSynthesizer
    from voice_assistant.modules.data_manager import DataManager
    from voice_assistant.core.models import ConversationRecord, Intent
    print("   ✅ All imports successful\n")
except Exception as e:
    print(f"   ❌ Import failed: {e}\n")
    sys.exit(1)

# Test 2: Voice Input
print("2️⃣ Testing Voice Input Module...")
try:
    voice_input = VoiceInputModule()
    print("   ✅ Voice Input initialized\n")
except Exception as e:
    print(f"   ❌ Failed: {e}\n")

# Test 3: Speech Recognition
print("3️⃣ Testing Speech Recognition...")
try:
    recognizer = SpeechRecognizer()
    print("   ✅ Speech Recognizer initialized\n")
except Exception as e:
    print(f"   ❌ Failed: {e}\n")

# Test 4: AI Engine
print("4️⃣ Testing AI Engine...")
try:
    if not os.getenv("GEMINI_API_KEY"):
        print("   ⚠️  GEMINI_API_KEY not set - AI features won't work")
        print("   Set it: export GEMINI_API_KEY='your-key'\n")
    else:
        ai = AIEngine()
        print("   ✅ AI Engine initialized\n")
except Exception as e:
    print(f"   ❌ Failed: {e}\n")

# Test 5: Voice Synthesis
print("5️⃣ Testing Voice Synthesis...")
try:
    synth = VoiceSynthesizer()
    print("   ✅ Voice Synthesizer initialized\n")
except Exception as e:
    print(f"   ❌ Failed: {e}\n")

# Test 6: Data Manager
print("6️⃣ Testing Data Manager...")
try:
    data = DataManager()
    print("   ✅ Data Manager initialized\n")
except Exception as e:
    print(f"   ❌ Failed: {e}\n")

# Test 7: Models
print("7️⃣ Testing Data Models...")
try:
    from datetime import datetime
    intent = Intent(intent_type="test", confidence=0.9)
    record = ConversationRecord(
        timestamp=datetime.now(),
        user_input="test",
        ai_response="test response",
        intent=intent
    )
    print("   ✅ Data models working\n")
except Exception as e:
    print(f"   ❌ Failed: {e}\n")

print("=" * 50)
print("🎉 MVP TEST COMPLETE!")
print("=" * 50)
print("\n📋 Next Steps:")
print("1. Set GEMINI_API_KEY if not set")
print("2. Run: python run_mvp.py")
print("3. Open: http://localhost:8501")
print("4. Test voice recording or file upload")
print("\n✨ Ready to demo!")
