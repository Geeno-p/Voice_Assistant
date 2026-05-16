"""
Voice Assistant Modules

This package contains all the core processing modules for the voice assistant:
- VoiceInputModule: Audio capture and validation
- SpeechRecognizer: Speech-to-text conversion
- PatternExtractor: Text pattern analysis using RegEx
- IntentClassifier: Intent classification and routing
- AgenticController: Workflow management and routing
- AIEngine: AI response generation using Gemini
- VoiceSynthesizer: Text-to-speech synthesis
- DataManager: Conversation data persistence
"""

from voice_assistant.modules.voice_input_module import VoiceInputModule

__all__ = ['VoiceInputModule']