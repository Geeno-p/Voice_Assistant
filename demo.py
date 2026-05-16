#!/usr/bin/env python3
"""Quick Demo Script - Test MVP Components"""
import os
from pathlib import Path
from datetime import datetime
from voice_assistant.modules.ai_engine import AIEngine
from voice_assistant.modules.voice_synthesis import VoiceSynthesizer
from voice_assistant.modules.data_manager import DataManager
from voice_assistant.core.models import ConversationRecord

def main():
    print("🎤 Voice Assistant MVP Demo\n")
    
    # Check API key
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("❌ GEMINI_API_KEY not set!")
        print("Set it: export GEMINI_API_KEY='your-key'")
        return
    
    # Initialize
    print("Initializing components...")
    ai = AIEngine(api_key)
    tts = VoiceSynthesizer()
    data = DataManager()
    print("✅ Ready!\n")
    
    # Demo conversation
    test_inputs = [
        "Hello, how are you?",
        "What's the weather like today?",
        "Tell me a joke"
    ]
    
    for user_input in test_inputs:
        print(f"👤 You: {user_input}")
        
        # Generate response
        response = ai.generate_response(user_input)
        print(f"🤖 AI: {response.text}\n")
        
        # Speak (optional - comment out if no audio)
        try:
            tts.speak(response.text)
        except:
            print("(TTS skipped)")
        
        # Save
        record = ConversationRecord(
            timestamp=datetime.now(),
            user_input=user_input,
            transcription=user_input,
            ai_response=response.text,
            confidence=response.confidence
        )
        data.save_conversation(record)
    
    print("\n✅ Demo complete! Check data/conversations/conversations.csv")
    print("\nTo run web interface: streamlit run web_app.py")

if __name__ == "__main__":
    main()
