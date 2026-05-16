"""
Custom exception hierarchy for the Voice Agentic AI Assistant.

This module defines all custom exceptions used throughout the system,
organized in a hierarchy for proper error categorization and handling.
Each exception type corresponds to a specific component or error domain.

Requirements: 9.1, 9.2, 12.3
"""

from datetime import datetime
from typing import Any, Dict, List, Optional
from voice_assistant.core.models import ErrorResponse


class VoiceAssistantError(Exception):
    """
    Base exception for all Voice Assistant errors.
    
    This is the root exception class for the entire system. All specific
    exception types inherit from this class, allowing for broad exception
    catching when needed.
    
    Attributes:
        message: Human-readable error message
        error_code: Categorized error identifier
        details: Additional error context and details
        recovery_suggestions: List of suggested recovery actions
    
    Requirements: 9.1, 9.2, 12.3
    """
    
    def __init__(
        self,
        message: str,
        error_code: str = "VOICE_ASSISTANT_ERROR",
        details: Optional[Dict[str, Any]] = None,
        recovery_suggestions: Optional[List[str]] = None
    ):
        """
        Initialize VoiceAssistantError.
        
        Args:
            message: User-friendly error message
            error_code: Categorized error identifier
            details: Additional error context
            recovery_suggestions: Suggested recovery actions
        """
        self.message = message
        self.error_code = error_code
        self.details = details or {}
        self.recovery_suggestions = recovery_suggestions or []
        self.timestamp = datetime.now()
        
        super().__init__(self.message)
    
    def to_error_response(self) -> ErrorResponse:
        """
        Convert exception to ErrorResponse object.
        
        Returns:
            ErrorResponse object with exception details
        """
        return ErrorResponse(
            error_code=self.error_code,
            message=self.message,
            details=self.details,
            timestamp=self.timestamp,
            recovery_suggestions=self.recovery_suggestions
        )
    
    def __str__(self) -> str:
        """Return string representation of error."""
        return f"[{self.error_code}] {self.message}"


class AudioProcessingError(VoiceAssistantError):
    """
    Exception for errors related to audio processing.
    
    This exception is raised when audio capture, loading, validation,
    or preprocessing fails. Common causes include:
    - Microphone access denied
    - Unsupported audio format
    - Corrupted audio file
    - Audio quality issues
    
    Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 9.3
    """
    
    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
        recovery_suggestions: Optional[List[str]] = None
    ):
        """
        Initialize AudioProcessingError.
        
        Args:
            message: User-friendly error message
            details: Additional error context
            recovery_suggestions: Suggested recovery actions
        """
        if recovery_suggestions is None:
            recovery_suggestions = [
                "Check microphone permissions",
                "Try uploading an audio file instead",
                "Ensure audio format is WAV, MP3, or FLAC"
            ]
        
        super().__init__(
            message=message,
            error_code="AUDIO_PROCESSING_ERROR",
            details=details or {},
            recovery_suggestions=recovery_suggestions
        )


class RecognitionError(VoiceAssistantError):
    """
    Exception for errors related to speech recognition.
    
    This exception is raised when speech-to-text conversion fails.
    Common causes include:
    - Speech recognition service unavailable
    - Audio quality too poor for recognition
    - Confidence score below threshold
    - Unsupported language
    
    Requirements: 2.1, 2.2, 2.3, 2.4, 2.5
    """
    
    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
        recovery_suggestions: Optional[List[str]] = None
    ):
        """
        Initialize RecognitionError.
        
        Args:
            message: User-friendly error message
            details: Additional error context
            recovery_suggestions: Suggested recovery actions
        """
        if recovery_suggestions is None:
            recovery_suggestions = [
                "Try speaking more clearly",
                "Reduce background noise",
                "Check internet connection for online recognition",
                "Try again with a different audio file"
            ]
        
        super().__init__(
            message=message,
            error_code="RECOGNITION_ERROR",
            details=details or {},
            recovery_suggestions=recovery_suggestions
        )


class AIEngineError(VoiceAssistantError):
    """Alias for AIServiceError for backward compatibility."""
    pass


class AIServiceError(VoiceAssistantError):
    """
    Exception for errors related to AI service integration.
    
    This exception is raised when Gemini AI or other AI services fail.
    Common causes include:
    - API key invalid or missing
    - API rate limit exceeded
    - Service temporarily unavailable
    - Network connectivity issues
    - Invalid request format
    
    Requirements: 5.1, 5.2, 5.3, 5.5, 5.6, 9.4, 9.6
    """
    
    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
        recovery_suggestions: Optional[List[str]] = None
    ):
        """
        Initialize AIServiceError.
        
        Args:
            message: User-friendly error message
            details: Additional error context
            recovery_suggestions: Suggested recovery actions
        """
        if recovery_suggestions is None:
            recovery_suggestions = [
                "Check your internet connection",
                "Verify API key configuration",
                "Try again in a few moments",
                "Contact support if problem persists"
            ]
        
        super().__init__(
            message=message,
            error_code="AI_SERVICE_ERROR",
            details=details or {},
            recovery_suggestions=recovery_suggestions
        )


class DataPersistenceError(VoiceAssistantError):
    """
    Exception for errors related to data storage and retrieval.
    
    This exception is raised when CSV operations, data validation,
    or file operations fail. Common causes include:
    - File permission denied
    - Disk space exhausted
    - Corrupted CSV file
    - Concurrent access conflicts
    - Invalid data format
    
    Requirements: 7.1, 7.2, 7.3, 7.4, 7.5, 7.6, 8.1, 8.2, 8.3
    """
    
    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
        recovery_suggestions: Optional[List[str]] = None
    ):
        """
        Initialize DataPersistenceError.
        
        Args:
            message: User-friendly error message
            details: Additional error context
            recovery_suggestions: Suggested recovery actions
        """
        if recovery_suggestions is None:
            recovery_suggestions = [
                "Check file permissions",
                "Ensure sufficient disk space",
                "Try again in a few moments",
                "Contact support if problem persists"
            ]
        
        super().__init__(
            message=message,
            error_code="DATA_PERSISTENCE_ERROR",
            details=details or {},
            recovery_suggestions=recovery_suggestions
        )


class ValidationError(VoiceAssistantError):
    """
    Exception for input validation and data format errors.
    
    This exception is raised when user input or data fails validation.
    Common causes include:
    - Invalid data format
    - Missing required fields
    - Data out of acceptable range
    - Malicious input patterns
    
    Requirements: 9.5
    """
    
    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
        recovery_suggestions: Optional[List[str]] = None
    ):
        """
        Initialize ValidationError.
        
        Args:
            message: User-friendly error message
            details: Additional error context
            recovery_suggestions: Suggested recovery actions
        """
        if recovery_suggestions is None:
            recovery_suggestions = [
                "Check input format and try again",
                "Ensure all required fields are provided",
                "Review error details for specific issues"
            ]
        
        super().__init__(
            message=message,
            error_code="VALIDATION_ERROR",
            details=details or {},
            recovery_suggestions=recovery_suggestions
        )


class PatternExtractionError(VoiceAssistantError):
    """
    Exception for errors related to pattern extraction.
    
    This exception is raised when RegEx pattern extraction fails.
    Common causes include:
    - Invalid RegEx pattern
    - Text processing failure
    - Malformed input text
    
    Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.7
    """
    
    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
        recovery_suggestions: Optional[List[str]] = None
    ):
        """
        Initialize PatternExtractionError.
        
        Args:
            message: User-friendly error message
            details: Additional error context
            recovery_suggestions: Suggested recovery actions
        """
        if recovery_suggestions is None:
            recovery_suggestions = [
                "Check input text format",
                "Try with simpler input",
                "Contact support if problem persists"
            ]
        
        super().__init__(
            message=message,
            error_code="PATTERN_EXTRACTION_ERROR",
            details=details or {},
            recovery_suggestions=recovery_suggestions
        )


class IntentClassificationError(VoiceAssistantError):
    """
    Exception for errors related to intent classification.
    
    This exception is raised when intent classification fails.
    Common causes include:
    - Insufficient pattern data
    - Ambiguous intent
    - Classification confidence too low
    
    Requirements: 4.1, 4.2, 4.3
    """
    
    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
        recovery_suggestions: Optional[List[str]] = None
    ):
        """
        Initialize IntentClassificationError.
        
        Args:
            message: User-friendly error message
            details: Additional error context
            recovery_suggestions: Suggested recovery actions
        """
        if recovery_suggestions is None:
            recovery_suggestions = [
                "Try rephrasing your request",
                "Provide more context",
                "Try a simpler command"
            ]
        
        super().__init__(
            message=message,
            error_code="INTENT_CLASSIFICATION_ERROR",
            details=details or {},
            recovery_suggestions=recovery_suggestions
        )


class VoiceSynthesisError(VoiceAssistantError):
    """Alias for SynthesisError for backward compatibility."""
    pass


class SynthesisError(VoiceAssistantError):
    """
    Exception for errors related to voice synthesis.
    
    This exception is raised when text-to-speech conversion fails.
    Common causes include:
    - Synthesis engine unavailable
    - Invalid text format
    - Audio output device error
    
    Requirements: 6.1, 6.2, 6.3, 6.4, 6.5
    """
    
    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
        recovery_suggestions: Optional[List[str]] = None
    ):
        """
        Initialize SynthesisError.
        
        Args:
            message: User-friendly error message
            details: Additional error context
            recovery_suggestions: Suggested recovery actions
        """
        if recovery_suggestions is None:
            recovery_suggestions = [
                "Check audio output device",
                "Try again in a few moments",
                "Contact support if problem persists"
            ]
        
        super().__init__(
            message=message,
            error_code="SYNTHESIS_ERROR",
            details=details or {},
            recovery_suggestions=recovery_suggestions
        )


class NetworkError(VoiceAssistantError):
    """
    Exception for network connectivity errors.
    
    This exception is raised when network operations fail.
    Common causes include:
    - No internet connection
    - DNS resolution failure
    - Connection timeout
    - Server unreachable
    
    Requirements: 9.4, 9.6
    """
    
    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
        recovery_suggestions: Optional[List[str]] = None
    ):
        """
        Initialize NetworkError.
        
        Args:
            message: User-friendly error message
            details: Additional error context
            recovery_suggestions: Suggested recovery actions
        """
        if recovery_suggestions is None:
            recovery_suggestions = [
                "Check your internet connection",
                "Try again in a few moments",
                "Check if the service is available"
            ]
        
        super().__init__(
            message=message,
            error_code="NETWORK_ERROR",
            details=details or {},
            recovery_suggestions=recovery_suggestions
        )


class TimeoutError(VoiceAssistantError):
    """
    Exception for operation timeout errors.
    
    This exception is raised when operations exceed time limits.
    Common causes include:
    - Slow network connection
    - Service overload
    - Unresponsive external service
    
    Requirements: 9.4, 9.6, 11.1, 11.5
    """
    
    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
        recovery_suggestions: Optional[List[str]] = None
    ):
        """
        Initialize TimeoutError.
        
        Args:
            message: User-friendly error message
            details: Additional error context
            recovery_suggestions: Suggested recovery actions
        """
        if recovery_suggestions is None:
            recovery_suggestions = [
                "Check your internet connection",
                "Try again in a few moments",
                "Try with a simpler request"
            ]
        
        super().__init__(
            message=message,
            error_code="TIMEOUT_ERROR",
            details=details or {},
            recovery_suggestions=recovery_suggestions
        )
