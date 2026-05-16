"""
Voice Input Module for the Voice Agentic AI Assistant.

This module handles audio input capture from multiple sources (microphone and files),
validates audio formats, and performs audio quality assessment. It serves as the
first component in the voice processing pipeline.

The module supports:
- Microphone audio capture with configurable duration
- Audio file loading with format validation (WAV, MP3, FLAC)
- Audio quality assessment and preprocessing
- Comprehensive error handling for device access and format issues

Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 9.3
"""

import logging
import os
from pathlib import Path
from typing import Optional, Tuple
import wave
import struct
import math

try:
    import pyaudio
    PYAUDIO_AVAILABLE = True
except ImportError:
    PYAUDIO_AVAILABLE = False

try:
    from pydub import AudioSegment
    PYDUB_AVAILABLE = True
except ImportError:
    PYDUB_AVAILABLE = False

from voice_assistant.core.models import AudioData
from voice_assistant.core.exceptions import (
    AudioProcessingError,
    ValidationError,
    VoiceAssistantError
)


# Configure logging
logger = logging.getLogger(__name__)


class VoiceInputModule:
    """
    Handles audio input capture and validation from multiple sources.
    
    This module provides methods to capture audio from the system microphone
    or load audio from files. It validates audio formats, assesses audio quality,
    and returns AudioData objects for downstream processing.
    
    Supported audio formats: WAV, MP3, FLAC
    
    Attributes:
        SUPPORTED_FORMATS: Set of supported audio formats
        SAMPLE_RATE: Default sample rate for microphone capture (16000 Hz)
        CHUNK_SIZE: Audio chunk size for processing (1024 samples)
        CHANNELS: Number of audio channels (1 = mono)
        SAMPLE_WIDTH: Sample width in bytes (2 = 16-bit)
        MIN_DURATION: Minimum audio duration in seconds
        MAX_DURATION: Maximum audio duration in seconds
    
    Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 9.3
    """
    
    # Supported audio formats
    SUPPORTED_FORMATS = {'wav', 'mp3', 'flac'}
    
    # Audio capture parameters
    SAMPLE_RATE = 16000  # Hz
    CHUNK_SIZE = 1024    # samples
    CHANNELS = 1         # mono
    SAMPLE_WIDTH = 2     # bytes (16-bit)
    
    # Duration constraints
    MIN_DURATION = 0.5   # seconds
    MAX_DURATION = 300   # seconds (5 minutes)
    
    def __init__(self):
        """
        Initialize the Voice Input Module.
        
        Raises:
            AudioProcessingError: If PyAudio is not available
        """
        if not PYAUDIO_AVAILABLE:
            logger.warning(
                "PyAudio not available. Microphone capture will not work. "
                "Install with: pip install pyaudio"
            )
        
        self.audio = None
        if PYAUDIO_AVAILABLE:
            try:
                self.audio = pyaudio.PyAudio()
            except Exception as e:
                logger.error(f"Failed to initialize PyAudio: {e}")
                self.audio = None
    
    def capture_microphone_audio(self, duration: int = 5) -> AudioData:
        """
        Capture audio from the system microphone.
        
        This method records audio from the default microphone device for the
        specified duration. The audio is captured at 16kHz sample rate in mono
        format (16-bit PCM).
        
        Args:
            duration: Recording duration in seconds (1-30, default: 5)
        
        Returns:
            AudioData object containing captured audio and metadata
        
        Raises:
            AudioProcessingError: If microphone access is denied or recording fails
            ValidationError: If duration is invalid
        
        Requirements: 1.1, 1.3, 9.3
        """
        # Validate duration
        if not isinstance(duration, int) or duration < 1 or duration > 30:
            raise ValidationError(
                message="Recording duration must be between 1 and 30 seconds",
                details={"provided_duration": duration},
                recovery_suggestions=["Specify a duration between 1 and 30 seconds"]
            )
        
        if not PYAUDIO_AVAILABLE or self.audio is None:
            raise AudioProcessingError(
                message="Microphone capture is not available. PyAudio is not installed.",
                details={"reason": "PyAudio not available"},
                recovery_suggestions=[
                    "Install PyAudio: pip install pyaudio",
                    "Use file upload instead of microphone capture"
                ]
            )
        
        try:
            logger.info(f"Starting microphone capture for {duration} seconds")
            
            # Open microphone stream
            try:
                # Use pyaudio constant for format (8 is the value for paInt16)
                import pyaudio as pa
                stream = self.audio.open(
                    format=pa.paInt16,
                    channels=self.CHANNELS,
                    rate=self.SAMPLE_RATE,
                    input=True,
                    frames_per_buffer=self.CHUNK_SIZE
                )
            except Exception as e:
                raise AudioProcessingError(
                    message="Failed to access microphone. Permission may be denied.",
                    details={"error": str(e)},
                    recovery_suggestions=[
                        "Check microphone permissions in system settings",
                        "Ensure no other application is using the microphone",
                        "Try uploading an audio file instead"
                    ]
                )
            
            # Record audio
            frames = []
            try:
                for _ in range(0, int(self.SAMPLE_RATE / self.CHUNK_SIZE * duration)):
                    data = stream.read(self.CHUNK_SIZE, exception_on_overflow=False)
                    frames.append(data)
            except Exception as e:
                stream.stop_stream()
                stream.close()
                raise AudioProcessingError(
                    message="Error occurred during audio recording",
                    details={"error": str(e)},
                    recovery_suggestions=["Try recording again"]
                )
            
            # Close stream
            stream.stop_stream()
            stream.close()
            
            # Convert frames to bytes
            raw_data = b''.join(frames)
            
            # Calculate actual duration
            actual_duration = len(raw_data) / (self.SAMPLE_RATE * self.SAMPLE_WIDTH)
            
            # Assess audio quality
            quality_score = self._assess_audio_quality(raw_data)
            
            logger.info(
                f"Microphone capture completed: {actual_duration:.2f}s, "
                f"quality: {quality_score:.2f}"
            )
            
            return AudioData(
                raw_data=raw_data,
                sample_rate=self.SAMPLE_RATE,
                duration=actual_duration,
                format='wav',
                quality_score=quality_score
            )
        
        except AudioProcessingError:
            raise
        except Exception as e:
            logger.error(f"Unexpected error during microphone capture: {e}")
            raise AudioProcessingError(
                message="Unexpected error during microphone capture",
                details={"error": str(e)},
                recovery_suggestions=["Try again or use file upload"]
            )
    
    def load_audio_file(self, file_path: str) -> AudioData:
        """
        Load audio from a file and validate format.
        
        This method loads audio from a file, validates the format is supported
        (WAV, MP3, or FLAC), and performs audio quality assessment. The audio
        is converted to a standard format (16kHz, mono, 16-bit PCM) for
        downstream processing.
        
        Args:
            file_path: Path to the audio file
        
        Returns:
            AudioData object containing loaded audio and metadata
        
        Raises:
            AudioProcessingError: If file cannot be loaded or format is unsupported
            ValidationError: If file path is invalid
        
        Requirements: 1.2, 1.5
        """
        # Validate file path
        if not isinstance(file_path, str) or not file_path.strip():
            raise ValidationError(
                message="File path must be a non-empty string",
                details={"provided_path": file_path},
                recovery_suggestions=["Provide a valid file path"]
            )
        
        file_path = Path(file_path)
        
        # Check if file exists
        if not file_path.exists():
            raise AudioProcessingError(
                message=f"Audio file not found: {file_path}",
                details={"file_path": str(file_path)},
                recovery_suggestions=["Check the file path and try again"]
            )
        
        # Get file extension
        file_ext = file_path.suffix.lower().lstrip('.')
        
        # Validate format
        if file_ext not in self.SUPPORTED_FORMATS:
            raise AudioProcessingError(
                message=f"Unsupported audio format: {file_ext}. "
                        f"Supported formats: {', '.join(sorted(self.SUPPORTED_FORMATS))}",
                details={
                    "file_path": str(file_path),
                    "format": file_ext,
                    "supported_formats": list(self.SUPPORTED_FORMATS)
                },
                recovery_suggestions=[
                    f"Convert the file to one of these formats: {', '.join(sorted(self.SUPPORTED_FORMATS))}",
                    "Use a different audio file"
                ]
            )
        
        try:
            logger.info(f"Loading audio file: {file_path}")
            
            if file_ext == 'wav':
                audio_data = self._load_wav_file(file_path)
            elif file_ext in ('mp3', 'flac'):
                if not PYDUB_AVAILABLE:
                    raise AudioProcessingError(
                        message=f"Cannot load {file_ext.upper()} files. pydub is not installed.",
                        details={"format": file_ext},
                        recovery_suggestions=[
                            f"Install pydub: pip install pydub",
                            "Convert the file to WAV format"
                        ]
                    )
                audio_data = self._load_audio_file_pydub(file_path, file_ext)
            
            logger.info(
                f"Audio file loaded: {audio_data.duration:.2f}s, "
                f"quality: {audio_data.quality_score:.2f}"
            )
            
            return audio_data
        
        except AudioProcessingError:
            raise
        except Exception as e:
            logger.error(f"Error loading audio file {file_path}: {e}")
            raise AudioProcessingError(
                message=f"Failed to load audio file: {str(e)}",
                details={"file_path": str(file_path), "error": str(e)},
                recovery_suggestions=[
                    "Ensure the file is a valid audio file",
                    "Try converting the file to WAV format",
                    "Use a different audio file"
                ]
            )
    
    def validate_audio_format(self, audio_data: AudioData) -> bool:
        """
        Validate audio data format and integrity.
        
        This method validates that the audio data is properly formatted and
        meets minimum quality requirements for speech recognition.
        
        Args:
            audio_data: AudioData object to validate
        
        Returns:
            True if audio data is valid
        
        Raises:
            ValidationError: If audio data is invalid
        
        Requirements: 1.3, 1.4
        """
        try:
            # Validate audio data object
            audio_data.validate()
            
            # Check format is supported
            if audio_data.format.lower() not in self.SUPPORTED_FORMATS:
                raise ValidationError(
                    message=f"Unsupported audio format: {audio_data.format}. "
                            f"Supported formats: {', '.join(sorted(self.SUPPORTED_FORMATS))}",
                    details={
                        "format": audio_data.format,
                        "supported_formats": list(self.SUPPORTED_FORMATS)
                    },
                    recovery_suggestions=[
                        f"Convert to one of these formats: {', '.join(sorted(self.SUPPORTED_FORMATS))}"
                    ]
                )
            
            # Check duration is within acceptable range
            if audio_data.duration < self.MIN_DURATION:
                raise ValidationError(
                    message=f"Audio duration too short: {audio_data.duration:.2f}s. "
                            f"Minimum duration: {self.MIN_DURATION}s",
                    details={"duration": audio_data.duration, "min_duration": self.MIN_DURATION},
                    recovery_suggestions=["Provide a longer audio recording"]
                )
            
            if audio_data.duration > self.MAX_DURATION:
                raise ValidationError(
                    message=f"Audio duration too long: {audio_data.duration:.2f}s. "
                            f"Maximum duration: {self.MAX_DURATION}s",
                    details={"duration": audio_data.duration, "max_duration": self.MAX_DURATION},
                    recovery_suggestions=["Provide a shorter audio recording"]
                )
            
            # Check sample rate is reasonable
            if audio_data.sample_rate < 8000 or audio_data.sample_rate > 48000:
                raise ValidationError(
                    message=f"Audio sample rate out of range: {audio_data.sample_rate}Hz. "
                            f"Expected: 8000-48000Hz",
                    details={"sample_rate": audio_data.sample_rate},
                    recovery_suggestions=["Resample the audio to 16000Hz"]
                )
            
            logger.info(f"Audio format validation passed: {audio_data.format}, "
                       f"{audio_data.duration:.2f}s, {audio_data.sample_rate}Hz")
            
            return True
        
        except ValidationError:
            raise
        except Exception as e:
            logger.error(f"Error validating audio format: {e}")
            raise ValidationError(
                message=f"Error validating audio format: {str(e)}",
                details={"error": str(e)},
                recovery_suggestions=["Check audio file integrity"]
            )
    
    def _load_wav_file(self, file_path: Path) -> AudioData:
        """
        Load a WAV file and extract audio data.
        
        Args:
            file_path: Path to WAV file
        
        Returns:
            AudioData object with loaded audio
        
        Raises:
            AudioProcessingError: If WAV file cannot be read
        """
        try:
            with wave.open(str(file_path), 'rb') as wav_file:
                # Get audio parameters
                n_channels = wav_file.getnchannels()
                sample_width = wav_file.getsampwidth()
                frame_rate = wav_file.getframerate()
                n_frames = wav_file.getnframes()
                
                # Read audio data
                raw_data = wav_file.readframes(n_frames)
                
                # Calculate duration
                duration = n_frames / frame_rate
                
                # Assess quality
                quality_score = self._assess_audio_quality(raw_data)
                
                return AudioData(
                    raw_data=raw_data,
                    sample_rate=frame_rate,
                    duration=duration,
                    format='wav',
                    quality_score=quality_score
                )
        
        except Exception as e:
            raise AudioProcessingError(
                message=f"Failed to read WAV file: {str(e)}",
                details={"file_path": str(file_path), "error": str(e)},
                recovery_suggestions=["Ensure the file is a valid WAV file"]
            )
    
    def _load_audio_file_pydub(self, file_path: Path, format_type: str) -> AudioData:
        """
        Load an audio file using pydub (MP3, FLAC, etc.).
        
        Args:
            file_path: Path to audio file
            format_type: Audio format (mp3, flac, etc.)
        
        Returns:
            AudioData object with loaded audio
        
        Raises:
            AudioProcessingError: If file cannot be read
        """
        try:
            # Load audio with pydub
            audio = AudioSegment.from_file(str(file_path), format=format_type)
            
            # Convert to mono, 16-bit, 16kHz if needed
            if audio.channels != 1:
                audio = audio.set_channels(1)
            if audio.sample_width != 2:
                audio = audio.set_sample_width(2)
            if audio.frame_rate != self.SAMPLE_RATE:
                audio = audio.set_frame_rate(self.SAMPLE_RATE)
            
            # Get raw audio data
            raw_data = audio.raw_data
            duration = len(audio) / 1000.0  # pydub duration is in milliseconds
            
            # Assess quality
            quality_score = self._assess_audio_quality(raw_data)
            
            return AudioData(
                raw_data=raw_data,
                sample_rate=self.SAMPLE_RATE,
                duration=duration,
                format=format_type,
                quality_score=quality_score
            )
        
        except Exception as e:
            raise AudioProcessingError(
                message=f"Failed to read {format_type.upper()} file: {str(e)}",
                details={"file_path": str(file_path), "format": format_type, "error": str(e)},
                recovery_suggestions=[
                    f"Ensure the file is a valid {format_type.upper()} file",
                    "Try converting to WAV format"
                ]
            )
    
    def _assess_audio_quality(self, raw_data: bytes) -> float:
        """
        Assess the quality of audio data.
        
        This method calculates a quality score based on audio characteristics
        such as RMS (root mean square) amplitude, which indicates signal strength
        and potential noise levels.
        
        Quality scoring:
        - Very quiet audio (RMS < 500): 0.3
        - Quiet audio (RMS 500-2000): 0.6
        - Normal audio (RMS 2000-10000): 0.9
        - Loud audio (RMS > 10000): 0.95
        
        Args:
            raw_data: Raw audio bytes (16-bit PCM)
        
        Returns:
            Quality score between 0.0 and 1.0
        """
        try:
            if not raw_data or len(raw_data) < 2:
                return 0.0
            
            # Convert bytes to samples (16-bit signed integers)
            samples = struct.unpack(f'<{len(raw_data)//2}h', raw_data)
            
            if not samples:
                return 0.0
            
            # Calculate RMS (root mean square) amplitude
            sum_of_squares = sum(s * s for s in samples)
            rms = math.sqrt(sum_of_squares / len(samples))
            
            # Calculate quality score based on RMS
            # Normalize RMS to 0-1 range
            if rms < 500:
                quality_score = 0.3
            elif rms < 2000:
                quality_score = 0.6
            elif rms < 10000:
                quality_score = 0.9
            else:
                quality_score = 0.95
            
            return min(1.0, max(0.0, quality_score))
        
        except Exception as e:
            logger.warning(f"Error assessing audio quality: {e}")
            return 0.5  # Return neutral score on error
    
    def __del__(self):
        """Clean up PyAudio resources."""
        if self.audio is not None:
            try:
                self.audio.terminate()
            except Exception as e:
                logger.warning(f"Error terminating PyAudio: {e}")
