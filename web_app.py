#!/usr/bin/env python3
"""Streamlit Web Interface - MVP"""
import streamlit as st
import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))

from voice_assistant.modules.voice_input_module import VoiceInputModule
from voice_assistant.modules.speech_recognition_module import SpeechRecognizer
from voice_assistant.modules.ai_engine import AIEngine
from voice_assistant.modules.voice_synthesis import VoiceSynthesizer
from voice_assistant.modules.data_manager import DataManager
from voice_assistant.core.models import ConversationRecord, Intent

st.set_page_config(page_title="Voice AI Assistant", page_icon="🎤", layout="wide")

# Initialize
@st.cache_resource
def init():
    try:
        return (
            VoiceInputModule(),
            SpeechRecognizer(),
            AIEngine(),
            VoiceSynthesizer(),
            DataManager()
        )
    except Exception as e:
        st.error(f"Init failed: {e}")
        return None, None, None, None, None

voice_in, recognizer, ai, synth, data = init()

st.title("🎤 Voice AI Assistant - MVP")

# Sidebar
with st.sidebar:
    st.header("Settings")
    voice_out = st.checkbox("Voice Output", value=True)
    if st.button("Clear History"):
        if ai:
            ai.clear_history()
        st.success("Cleared!")

# Main
tab1, tab2 = st.tabs(["Chat", "History"])

with tab1:
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🎙️ Record")
        dur = st.slider("Duration (sec)", 1, 10, 5)
        if st.button("Record", type="primary"):
            if all([voice_in, recognizer, ai]):
                with st.spinner("Recording..."):
                    try:
                        audio = voice_in.record_audio(duration=dur)
                        st.success("Recorded!")
                        
                        with st.spinner("Transcribing..."):
                            result = recognizer.transcribe_audio(audio)
                            st.info(f"You: {result.text}")
                            
                            with st.spinner("Thinking..."):
                                resp = ai.generate_response(result.text)
                                st.success(f"AI: {resp}")
                                
                                if voice_out and synth:
                                    synth.speak(resp)
                                
                                if data:
                                    rec = ConversationRecord(
                                        timestamp=datetime.now(),
                                        user_input=result.text,
                                        ai_response=resp,
                                        intent=Intent(intent_type="general", confidence=0.8)
                                    )
                                    data.save_conversation(rec)
                    except Exception as e:
                        st.error(f"Error: {e}")
    
    with col2:
        st.subheader("📁 Upload")
        file = st.file_uploader("Audio file", type=['wav', 'mp3', 'flac'])
        
        if file:
            st.info(f"File uploaded: {file.name}")
            if st.button("Process", type="primary", key="process_btn"):
                if all([voice_in, recognizer, ai]):
                    with st.spinner("Processing..."):
                        try:
                            temp = Path("data/audio") / file.name
                            temp.parent.mkdir(parents=True, exist_ok=True)
                            temp.write_bytes(file.getbuffer())
                            
                            st.write("Loading audio...")
                            audio = voice_in.load_audio_file(str(temp))
                            
                            st.write("Transcribing...")
                            result = recognizer.transcribe_audio(audio)
                            st.info(f"You: {result.text}")
                            
                            st.write("Generating response...")
                            resp = ai.generate_response(result.text)
                            st.success(f"AI: {resp}")
                            
                            if voice_out and synth:
                                st.write("Speaking...")
                                synth.speak(resp)
                            
                            if data:
                                rec = ConversationRecord(
                                    timestamp=datetime.now(),
                                    user_input=result.text,
                                    ai_response=resp,
                                    intent=Intent(intent_type="general", confidence=0.8)
                                )
                                data.save_conversation(rec)
                                st.success("✅ Complete!")
                        except Exception as e:
                            st.error(f"Error: {e}")
                            import traceback
                            st.code(traceback.format_exc())
        else:
            st.warning("Please upload an audio file first")

with tab2:
    st.subheader("📜 History")
    if data:
        hist = data.get_recent_conversations(20)
        if hist:
            for c in reversed(hist):
                with st.expander(f"{c.get('timestamp', '')} - {c.get('user_input', '')[:40]}..."):
                    st.write(f"**You:** {c.get('user_input', '')}")
                    st.write(f"**AI:** {c.get('ai_response', '')}")
        else:
            st.info("No history yet")

st.caption("MVP | Powered by Gemini")
