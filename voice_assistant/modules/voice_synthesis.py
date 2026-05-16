"""Voice Synthesis Module - MVP Version"""
import logging
import pyttsx3
from pathlib import Path
from voice_assistant.core.exceptions import VoiceSynthesisError

logger = logging.getLogger(__name__)

class VoiceSynthesizer:
    def __init__(self):
        try:
            self.engine = pyttsx3.init()
            self.engine.setProperty('rate', 150)
            self.engine.setProperty('volume', 0.9)
            logger.info("Voice synthesizer initialized")
        except Exception as e:
            logger.error(f"Failed to init TTS: {e}")
            raise VoiceSynthesisError(f"TTS init failed: {e}")
    
    def speak(self, text: str) -> None:
        try:
            logger.info(f"Speaking: {text[:50]}...")
            self.engine.say(text)
            self.engine.runAndWait()
        except Exception as e:
            logger.error(f"Speech synthesis failed: {e}")
            raise VoiceSynthesisError(f"Speech failed: {e}")
    
    def save_to_file(self, text: str, filepath: str) -> None:
        try:
            self.engine.save_to_file(text, filepath)
            self.engine.runAndWait()
            logger.info(f"Saved audio to {filepath}")
        except Exception as e:
            logger.error(f"Save audio failed: {e}")
            raise VoiceSynthesisError(f"Save failed: {e}")
