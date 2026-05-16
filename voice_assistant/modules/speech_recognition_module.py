"""
Speech Recognition Module - Converts speech audio to text.

This module implements the SpeechRecognizer class which converts speech audio
to text using the SpeechRecognition library with Google Speech Recognition API.
It includes confidence scoring, quality validation, and retry logic for
handling recognition errors.

Requirements: 2.1, 2.2, 2.3
"""

import logging
import time
from typing import Optional, Dict, Any
from dataclasses import dataclass
from datetime import datetime

import speech_recognition as sr

from voice_assistant.core.models import AudioData, TranscriptionResult
from voice_assistant.core.exceptions import (
    RecognitionError,
    ValidationError,
    NetworkError,
    TimeoutError as VoiceTimeoutError
)


logger = logging.getLogger(__name__)


@dataclass
class RecognitionConfig:
    """Configuration for speech recognition."""
    language: str = "en-US"
    max_retries: int = 3
    retry_delay: float = 1.0
    confidence_threshold: float = 0.7
    timeout: float = 10.0
    energy_threshold: int = 4000


class SpeechRecognizer:
    """
    Converts speech audio to text with confidence scoring and error handling.
    
    This class uses the SpeechRecognition library to convert audio data to text.
    It provides:
    - Speech-to-text conversion using Google Speech Recognition API
    - Confidence scoring for recognition results
    - Quality validation for transcription results
    - Retry logic for handling recognition errors
    - Multi-language support
    
    Attributes:
        recognizer: speech_recognition.Recognizer instance
        config: RecognitionConfig with settings
        last_confidence: Confidence score from last recognition
    """
    
    def __init__(self, config: Optional[RecognitionConfig] = None):
        """
        Initialize the SpeechRecognizer.
        
        Args:
            config: RecognitionConfig instance. If None, uses default config.
            
        Raises:
            RecognitionError: If speech_recognition library is not available
        """
        try:
            self.recognizer = sr.Recognizer()
            self.recognizer.energy_threshold = 4000
        except Exception as e:
            logger.error(f"Failed to initialize speech recognizer: {e}")
            raise RecognitionError(
                message="Failed to initialize speech recognizer",
                details={"error": str(e)},
                recovery_suggestions=[
                    "Ensure speech_recognition library is installed: pip install SpeechRecognition",
                    "Check that PyAudio is properly installed for microphone support"
                ]
            )
        
        self.config = config or RecognitionConfig()
        self.last_confidence: float = 0.0
        
        logger.info(f"SpeechRecognizer initialized with language: {self.config.language}")
    
    def transcribe_audio(
        self,
        audio_data: AudioData,
        language: Optional[str] = None
    ) -> TranscriptionResult:
        """
        Convert speech audio to text with confidence scoring.
        
        This method transcribes audio data to text using Google Speech Recognition API.
        It includes retry logic for handling transient failures and validates the
        quality of the transcription result.
        
        Args:
            audio_data: AudioData object containing audio to transcribe
            language: Language code (e.g., "en-US"). If None, uses config language.
            
        Returns:
            TranscriptionResult with transcribed text and confidence score
            
        Raises:
            ValidationError: If audio_data is invalid
            RecognitionError: If speech recognition fails after retries
            NetworkError: If network connectivity fails
            VoiceTimeoutError: If recognition times out
            
        Requirements: 2.1, 2.2, 2.3
        """
        # Validate input
        if not isinstance(audio_data, AudioData):
            raise ValidationError(
                message="audio_data must be an AudioData instance",
                details={"type": type(audio_data).__name__}
            )
        
        if not audio_data.validate():
            raise ValidationError(
                message="Invalid AudioData object",
                details={"audio_data": str(audio_data)}
            )
        
        # Use provided language or config language
        lang = language or self.config.language
        
        # Validate language code format
        if not self._is_valid_language_code(lang):
            raise ValidationError(
                message=f"Invalid language code: {lang}",
                details={"language": lang},
                recovery_suggestions=[
                    "Use standard language codes like 'en-US', 'es-ES', 'fr-FR'",
                    "See https://cloud.google.com/speech-to-text/docs/languages"
                ]
            )
        
        # Validate audio quality
        if audio_data.quality_score < 0.3:
            logger.warning(
                f"Audio quality is low (score: {audio_data.quality_score}). "
                "Recognition may be less accurate."
            )
        
        # Attempt transcription with retry logic
        start_time = time.time()
        last_error = None
        
        for attempt in range(self.config.max_retries):
            try:
                logger.debug(
                    f"Transcription attempt {attempt + 1}/{self.config.max_retries} "
                    f"for language {lang}"
                )
                
                # Convert AudioData to speech_recognition.AudioData
                sr_audio = self._convert_to_sr_audio(audio_data)
                
                # Perform recognition
                result = self._recognize_with_timeout(sr_audio, lang)
                
                processing_time = time.time() - start_time
                
                # Validate result
                if not result.get("text"):
                    raise RecognitionError(
                        message="Empty transcription result",
                        details={"attempt": attempt + 1}
                    )
                
                # Extract confidence and text
                text = result.get("text", "")
                confidence = result.get("confidence", 0.0)
                
                # Store confidence for later retrieval
                self.last_confidence = confidence
                
                # Validate confidence threshold
                if confidence < self.config.confidence_threshold:
                    logger.warning(
                        f"Confidence score {confidence} below threshold "
                        f"{self.config.confidence_threshold}"
                    )
                
                logger.info(
                    f"Successfully transcribed audio in {processing_time:.2f}s "
                    f"with confidence {confidence:.2f}"
                )
                
                return TranscriptionResult(
                    text=text,
                    confidence=confidence,
                    language=lang,
                    processing_time=processing_time
                )
            
            except sr.UnknownValueError as e:
                last_error = e
                logger.warning(
                    f"Could not understand audio (attempt {attempt + 1}). "
                    f"Error: {str(e)}"
                )
                
                if attempt < self.config.max_retries - 1:
                    time.sleep(self.config.retry_delay)
            
            except sr.RequestError as e:
                # Network or API error
                logger.error(f"API request failed: {str(e)}")
                
                if "Connection" in str(e) or "Network" in str(e):
                    raise NetworkError(
                        message="Network connectivity error during speech recognition",
                        details={"error": str(e)},
                        recovery_suggestions=[
                            "Check your internet connection",
                            "Verify that Google Speech Recognition API is accessible",
                            "Try again in a few moments"
                        ]
                    )
                
                last_error = e
                if attempt < self.config.max_retries - 1:
                    time.sleep(self.config.retry_delay)
            
            except Exception as e:
                logger.error(f"Unexpected error during transcription: {str(e)}")
                last_error = e
                if attempt < self.config.max_retries - 1:
                    time.sleep(self.config.retry_delay)
        
        # All retries exhausted
        processing_time = time.time() - start_time
        
        error_msg = (
            f"Speech recognition failed after {self.config.max_retries} attempts. "
            f"Last error: {str(last_error)}"
        )
        
        logger.error(error_msg)
        
        raise RecognitionError(
            message="Speech recognition failed",
            details={
                "attempts": self.config.max_retries,
                "last_error": str(last_error),
                "processing_time": processing_time,
                "language": lang
            },
            recovery_suggestions=[
                "Check audio quality and try again",
                "Ensure microphone is working properly",
                "Try with a different audio file",
                "Check internet connection for API access"
            ]
        )
    
    def get_confidence_score(self) -> float:
        """
        Get the confidence score from the last recognition.
        
        Returns:
            Confidence score (0.0 to 1.0) from the last transcription,
            or 0.0 if no transcription has been performed yet.
        """
        return self.last_confidence
    
    def set_language(self, language_code: str) -> None:
        """
        Set the language for speech recognition.
        
        Args:
            language_code: Language code (e.g., "en-US", "es-ES", "fr-FR")
            
        Raises:
            ValidationError: If language code is invalid
        """
        if not self._is_valid_language_code(language_code):
            raise ValidationError(
                message=f"Invalid language code: {language_code}",
                details={"language": language_code},
                recovery_suggestions=[
                    "Use standard language codes like 'en-US', 'es-ES', 'fr-FR'",
                    "See https://cloud.google.com/speech-to-text/docs/languages"
                ]
            )
        
        self.config.language = language_code
        logger.info(f"Language set to {language_code}")
    
    def set_confidence_threshold(self, threshold: float) -> None:
        """
        Set the minimum confidence threshold for recognition results.
        
        Args:
            threshold: Confidence threshold (0.0 to 1.0)
            
        Raises:
            ValidationError: If threshold is out of range
        """
        if not 0.0 <= threshold <= 1.0:
            raise ValidationError(
                message=f"Confidence threshold must be between 0.0 and 1.0, got {threshold}",
                details={"threshold": threshold}
            )
        
        self.config.confidence_threshold = threshold
        logger.info(f"Confidence threshold set to {threshold}")
    
    def set_max_retries(self, max_retries: int) -> None:
        """
        Set the maximum number of retry attempts.
        
        Args:
            max_retries: Maximum number of retries (1-10)
            
        Raises:
            ValidationError: If max_retries is out of range
        """
        if not 1 <= max_retries <= 10:
            raise ValidationError(
                message=f"max_retries must be between 1 and 10, got {max_retries}",
                details={"max_retries": max_retries}
            )
        
        self.config.max_retries = max_retries
        logger.info(f"Max retries set to {max_retries}")
    
    # Private helper methods
    
    def _convert_to_sr_audio(self, audio_data: AudioData) -> sr.AudioData:
        """
        Convert AudioData to speech_recognition.AudioData.
        
        Args:
            audio_data: AudioData object to convert
            
        Returns:
            speech_recognition.AudioData instance
            
        Raises:
            RecognitionError: If conversion fails
        """
        try:
            # speech_recognition.AudioData expects:
            # - frame_data: bytes
            # - sample_rate: int
            # - sample_width: int (bytes per sample, typically 2 for 16-bit)
            
            sr_audio = sr.AudioData(
                frame_data=audio_data.raw_data,
                sample_rate=audio_data.sample_rate,
                sample_width=2  # 16-bit audio
            )
            
            return sr_audio
        except Exception as e:
            logger.error(f"Failed to convert AudioData to sr.AudioData: {e}")
            raise RecognitionError(
                message="Failed to convert audio data format",
                details={"error": str(e), "audio_format": audio_data.format}
            )
    
    def _recognize_with_timeout(
        self,
        sr_audio: sr.AudioData,
        language: str
    ) -> Dict[str, Any]:
        """
        Perform speech recognition with timeout handling.
        
        Args:
            sr_audio: speech_recognition.AudioData instance
            language: Language code for recognition
            
        Returns:
            Dictionary with 'text' and 'confidence' keys
            
        Raises:
            sr.UnknownValueError: If audio cannot be understood
            sr.RequestError: If API request fails
            VoiceTimeoutError: If recognition times out
        """
        try:
            # Use Google Speech Recognition API
            response = self.recognizer.recognize_google(
                sr_audio,
                language=language,
                show_all=True  # Get all alternatives with confidence
            )
            
            # Extract best result
            if response:
                best_result = response[0]
                return {
                    "text": best_result.get("transcript", ""),
                    "confidence": best_result.get("confidence", 0.0)
                }
            else:
                raise sr.UnknownValueError("No recognition results returned")
        
        except sr.UnknownValueError:
            raise
        except sr.RequestError:
            raise
        except Exception as e:
            if "timeout" in str(e).lower():
                raise VoiceTimeoutError(
                    message="Speech recognition request timed out",
                    details={"error": str(e), "timeout": self.config.timeout}
                )
            raise
    
    @staticmethod
    def _is_valid_language_code(language_code: str) -> bool:
        """
        Validate language code format.
        
        Args:
            language_code: Language code to validate
            
        Returns:
            True if valid, False otherwise
        """
        if not isinstance(language_code, str) or not language_code:
            return False
        
        # Basic validation: should be like "en-US" or "en"
        parts = language_code.split("-")
        if len(parts) > 2:
            return False
        
        # Check language part (2-3 lowercase letters)
        if not (2 <= len(parts[0]) <= 3 and parts[0].isalpha() and parts[0].islower()):
            return False
        
        # Check region part if present (2 uppercase letters)
        if len(parts) == 2:
            if not (len(parts[1]) == 2 and parts[1].isalpha() and parts[1].isupper()):
                return False
        
        return True
