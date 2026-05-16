"""
Data models for the Voice Agentic AI Assistant.

This module defines all core data structures used throughout the system,
including audio data, transcription results, extracted patterns, intents,
and conversation records. All models use dataclasses for clean, type-safe
data handling with built-in validation methods.

Requirements: 7.2, 12.2
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List
import json


@dataclass
class AudioData:
    """
    Represents audio data captured from microphone or file.
    
    Attributes:
        raw_data: Raw audio bytes
        sample_rate: Sample rate in Hz (e.g., 16000, 44100)
        duration: Duration of audio in seconds
        format: Audio format (e.g., 'wav', 'mp3', 'flac')
        quality_score: Quality assessment score (0.0 to 1.0)
    
    Requirements: 1.1, 1.2, 1.3, 1.4, 1.5
    """
    raw_data: bytes
    sample_rate: int
    duration: float
    format: str
    quality_score: float
    
    def validate(self) -> bool:
        """
        Validate audio data integrity and format.
        
        Returns:
            True if audio data is valid
            
        Raises:
            ValueError: If audio data is invalid
        """
        if not isinstance(self.raw_data, bytes):
            raise ValueError("raw_data must be bytes")
        if len(self.raw_data) == 0:
            raise ValueError("raw_data cannot be empty")
        if self.sample_rate <= 0:
            raise ValueError("sample_rate must be positive")
        if self.duration <= 0:
            raise ValueError("duration must be positive")
        if not self.format:
            raise ValueError("format cannot be empty")
        if not (0.0 <= self.quality_score <= 1.0):
            raise ValueError("quality_score must be between 0.0 and 1.0")
        return True


@dataclass
class TranscriptionResult:
    """
    Represents the result of speech-to-text transcription.
    
    Attributes:
        text: Transcribed text from audio
        confidence: Confidence score of transcription (0.0 to 1.0)
        language: Language code (e.g., 'en-US', 'es-ES')
        processing_time: Time taken for transcription in seconds
    
    Requirements: 2.1, 2.2, 2.5
    """
    text: str
    confidence: float
    language: str
    processing_time: float
    
    def validate(self) -> bool:
        """
        Validate transcription result.
        
        Returns:
            True if transcription result is valid
            
        Raises:
            ValueError: If transcription result is invalid
        """
        if not isinstance(self.text, str):
            raise ValueError("text must be a string")
        if len(self.text) == 0:
            raise ValueError("text cannot be empty")
        if not (0.0 <= self.confidence <= 1.0):
            raise ValueError("confidence must be between 0.0 and 1.0")
        if not self.language:
            raise ValueError("language cannot be empty")
        if self.processing_time < 0:
            raise ValueError("processing_time cannot be negative")
        return True


@dataclass
class DatePattern:
    """
    Represents an extracted date pattern from text.
    
    Attributes:
        raw_text: Original text containing the date
        parsed_date: Parsed datetime object
        format_type: Format type (e.g., 'MM/DD/YYYY', 'DD-MM-YYYY', 'natural_language')
        confidence: Confidence score of date extraction (0.0 to 1.0)
    
    Requirements: 3.2, 3.7
    """
    raw_text: str
    parsed_date: datetime
    format_type: str
    confidence: float
    
    def validate(self) -> bool:
        """
        Validate date pattern.
        
        Returns:
            True if date pattern is valid
            
        Raises:
            ValueError: If date pattern is invalid
        """
        if not isinstance(self.raw_text, str):
            raise ValueError("raw_text must be a string")
        if not self.raw_text:
            raise ValueError("raw_text cannot be empty")
        if not isinstance(self.parsed_date, datetime):
            raise ValueError("parsed_date must be a datetime object")
        if not self.format_type:
            raise ValueError("format_type cannot be empty")
        if not (0.0 <= self.confidence <= 1.0):
            raise ValueError("confidence must be between 0.0 and 1.0")
        return True


@dataclass
class ExtractedPatterns:
    """
    Represents all extracted patterns from text.
    
    Attributes:
        greetings: List of greeting patterns found
        dates: List of date patterns found
        emails: List of email addresses found
        phone_numbers: List of phone numbers found
        keywords: List of keywords/commands found
    
    Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.7
    """
    greetings: List[str] = field(default_factory=list)
    dates: List[DatePattern] = field(default_factory=list)
    emails: List[str] = field(default_factory=list)
    phone_numbers: List[str] = field(default_factory=list)
    keywords: List[str] = field(default_factory=list)
    
    def validate(self) -> bool:
        """
        Validate extracted patterns.
        
        Returns:
            True if all patterns are valid
            
        Raises:
            ValueError: If any pattern is invalid
        """
        if not isinstance(self.greetings, list):
            raise ValueError("greetings must be a list")
        if not isinstance(self.dates, list):
            raise ValueError("dates must be a list")
        if not isinstance(self.emails, list):
            raise ValueError("emails must be a list")
        if not isinstance(self.phone_numbers, list):
            raise ValueError("phone_numbers must be a list")
        if not isinstance(self.keywords, list):
            raise ValueError("keywords must be a list")
        
        # Validate each date pattern
        for date_pattern in self.dates:
            if not isinstance(date_pattern, DatePattern):
                raise ValueError("All dates must be DatePattern objects")
            date_pattern.validate()
        
        return True
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert patterns to dictionary for JSON serialization.
        
        Returns:
            Dictionary representation of patterns
        """
        return {
            'greetings': self.greetings,
            'dates': [
                {
                    'raw_text': dp.raw_text,
                    'parsed_date': dp.parsed_date.isoformat(),
                    'format_type': dp.format_type,
                    'confidence': dp.confidence
                }
                for dp in self.dates
            ],
            'emails': self.emails,
            'phone_numbers': self.phone_numbers,
            'keywords': self.keywords
        }


@dataclass
class Intent:
    """
    Represents the classified intent from user input.
    
    Attributes:
        category: Intent category (greeting, task_management, note_taking, 
                 information_request, summarization)
        confidence: Confidence score of intent classification (0.0 to 1.0)
        extracted_entities: Dictionary of extracted entities relevant to intent
        action_parameters: Dictionary of parameters for action execution
    
    Requirements: 4.1, 4.2, 4.3
    """
    category: str
    confidence: float
    extracted_entities: Dict[str, Any] = field(default_factory=dict)
    action_parameters: Dict[str, Any] = field(default_factory=dict)
    
    # Valid intent categories
    VALID_CATEGORIES = {
        'greeting',
        'task_management',
        'note_taking',
        'information_request',
        'summarization'
    }
    
    def validate(self) -> bool:
        """
        Validate intent.
        
        Returns:
            True if intent is valid
            
        Raises:
            ValueError: If intent is invalid
        """
        if not isinstance(self.category, str):
            raise ValueError("category must be a string")
        if self.category not in self.VALID_CATEGORIES:
            raise ValueError(f"category must be one of {self.VALID_CATEGORIES}")
        if not (0.0 <= self.confidence <= 1.0):
            raise ValueError("confidence must be between 0.0 and 1.0")
        if not isinstance(self.extracted_entities, dict):
            raise ValueError("extracted_entities must be a dictionary")
        if not isinstance(self.action_parameters, dict):
            raise ValueError("action_parameters must be a dictionary")
        return True


@dataclass
class ConversationRecord:
    """
    Represents a single conversation interaction record.
    
    Attributes:
        id: Unique identifier for the conversation record
        timestamp: When the interaction occurred
        user_transcript: User's spoken input (transcribed)
        ai_response: AI-generated response
        intent: Detected user intent
        patterns: Extracted patterns from user input
        processing_time: Total processing time in seconds
        confidence_scores: Dictionary of confidence scores for various components
    
    Requirements: 7.1, 7.2, 7.3, 8.1, 8.2, 8.3
    """
    id: str
    timestamp: datetime
    user_transcript: str
    ai_response: str
    intent: str
    patterns: ExtractedPatterns
    processing_time: float
    confidence_scores: Dict[str, float] = field(default_factory=dict)
    
    def validate(self) -> bool:
        """
        Validate conversation record.
        
        Returns:
            True if conversation record is valid
            
        Raises:
            ValueError: If conversation record is invalid
        """
        if not isinstance(self.id, str):
            raise ValueError("id must be a string")
        if not self.id:
            raise ValueError("id cannot be empty")
        if not isinstance(self.timestamp, datetime):
            raise ValueError("timestamp must be a datetime object")
        if not isinstance(self.user_transcript, str):
            raise ValueError("user_transcript must be a string")
        if len(self.user_transcript) > 5000:
            raise ValueError("user_transcript cannot exceed 5000 characters")
        if not isinstance(self.ai_response, str):
            raise ValueError("ai_response must be a string")
        if len(self.ai_response) > 2000:
            raise ValueError("ai_response cannot exceed 2000 characters")
        if not isinstance(self.intent, str):
            raise ValueError("intent must be a string")
        if not self.intent:
            raise ValueError("intent cannot be empty")
        if not isinstance(self.patterns, ExtractedPatterns):
            raise ValueError("patterns must be an ExtractedPatterns object")
        self.patterns.validate()
        if self.processing_time < 0:
            raise ValueError("processing_time cannot be negative")
        if not isinstance(self.confidence_scores, dict):
            raise ValueError("confidence_scores must be a dictionary")
        
        # Validate all confidence scores are between 0.0 and 1.0
        for key, score in self.confidence_scores.items():
            if not isinstance(score, (int, float)):
                raise ValueError(f"confidence_scores[{key}] must be numeric")
            if not (0.0 <= score <= 1.0):
                raise ValueError(f"confidence_scores[{key}] must be between 0.0 and 1.0")
        
        return True
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert conversation record to dictionary for CSV storage.
        
        Returns:
            Dictionary representation of conversation record
        """
        return {
            'id': self.id,
            'timestamp': self.timestamp.isoformat(),
            'user_transcript': self.user_transcript,
            'ai_response': self.ai_response,
            'intent': self.intent,
            'patterns_json': json.dumps(self.patterns.to_dict()),
            'processing_time': self.processing_time,
            'confidence_scores_json': json.dumps(self.confidence_scores)
        }


@dataclass
class ConversationContext:
    """
    Represents the context for an ongoing conversation.
    
    Attributes:
        conversation_id: Unique identifier for the conversation
        history: List of conversation records in this conversation
        user_preferences: User-specific preferences and settings
        session_metadata: Session-level metadata
    
    Requirements: 5.2, 5.3
    """
    conversation_id: str
    history: List[ConversationRecord] = field(default_factory=list)
    user_preferences: Dict[str, Any] = field(default_factory=dict)
    session_metadata: Dict[str, Any] = field(default_factory=dict)
    
    def validate(self) -> bool:
        """
        Validate conversation context.
        
        Returns:
            True if conversation context is valid
            
        Raises:
            ValueError: If conversation context is invalid
        """
        if not isinstance(self.conversation_id, str):
            raise ValueError("conversation_id must be a string")
        if not self.conversation_id:
            raise ValueError("conversation_id cannot be empty")
        if not isinstance(self.history, list):
            raise ValueError("history must be a list")
        
        # Validate each record in history
        for record in self.history:
            if not isinstance(record, ConversationRecord):
                raise ValueError("All history items must be ConversationRecord objects")
            record.validate()
        
        if not isinstance(self.user_preferences, dict):
            raise ValueError("user_preferences must be a dictionary")
        if not isinstance(self.session_metadata, dict):
            raise ValueError("session_metadata must be a dictionary")
        
        return True


@dataclass
class ErrorResponse:
    """
    Represents a standardized error response.
    
    Attributes:
        error_code: Categorized error identifier
        message: User-friendly error message
        details: Dictionary of technical error details
        timestamp: When the error occurred
        recovery_suggestions: List of suggested recovery actions
    
    Requirements: 9.1, 9.2, 12.3
    """
    error_code: str
    message: str
    details: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)
    recovery_suggestions: List[str] = field(default_factory=list)
    
    def validate(self) -> bool:
        """
        Validate error response.
        
        Returns:
            True if error response is valid
            
        Raises:
            ValueError: If error response is invalid
        """
        if not isinstance(self.error_code, str):
            raise ValueError("error_code must be a string")
        if not self.error_code:
            raise ValueError("error_code cannot be empty")
        if not isinstance(self.message, str):
            raise ValueError("message must be a string")
        if not self.message:
            raise ValueError("message cannot be empty")
        if not isinstance(self.details, dict):
            raise ValueError("details must be a dictionary")
        if not isinstance(self.timestamp, datetime):
            raise ValueError("timestamp must be a datetime object")
        if not isinstance(self.recovery_suggestions, list):
            raise ValueError("recovery_suggestions must be a list")
        
        return True
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert error response to dictionary for JSON serialization.
        
        Returns:
            Dictionary representation of error response
        """
        return {
            'error_code': self.error_code,
            'message': self.message,
            'details': self.details,
            'timestamp': self.timestamp.isoformat(),
            'recovery_suggestions': self.recovery_suggestions
        }
