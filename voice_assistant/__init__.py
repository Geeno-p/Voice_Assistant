"""
Voice Agentic AI Assistant

A sophisticated conversational system that processes voice input through a complete pipeline:
audio capture → speech recognition → text analysis → intent classification → 
AI response generation → speech synthesis → data persistence.

Author: Voice Assistant Team
Version: 1.0.0
"""

__version__ = "1.0.0"
__author__ = "Voice Assistant Team"

# Core modules
from .core import *
from .config import Config
from .utils.logger import get_logger

# Main components (will be imported as they're implemented)
# from .modules.voice_input import VoiceInputModule
# from .modules.speech_recognizer import SpeechRecognizer
# from .modules.pattern_extractor import PatternExtractor
# from .modules.intent_classifier import IntentClassifier
# from .modules.agentic_controller import AgenticController
# from .modules.ai_engine import AIEngine
# from .modules.voice_synthesizer import VoiceSynthesizer
# from .modules.data_manager import DataManager

__all__ = [
    "Config",
    "get_logger",
]