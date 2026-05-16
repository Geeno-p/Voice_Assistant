"""
Unit tests for the Voice Input Module.

Tests cover:
- Microphone audio capture (mocked)
- Audio file loading (WAV, MP3, FLAC)
- Audio format validation
- Audio quality assessment
- Error handling for various failure scenarios

Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 9.3
"""

import pytest
import tempfile
import wave
import struct
import sys
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime

from voice_assistant.modules.voice_input_module import VoiceInputModule
from voice_assistant.core.models import AudioData
from voice_assistant.core.exceptions import (
    AudioProcessingError,
    ValidationError
)


class TestVoiceInputModuleInit:
    """Test VoiceInputModule initialization."""
    
    def test_init_without_pyaudio(self):
        """Test initialization when PyAudio is not available."""
        with patch('voice_assistant.modules.voice_input_module.PYAUDIO_AVAILABLE', False):
            module = VoiceInputModule()
            assert module.audio is None


class TestMicrophoneCapture:
    """Test microphone audio capture functionality."""
    
    def test_capture_microphone_audio_success(self):
        """Test successful microphone audio capture."""
        # Create sample audio data (1 second of silence)
        sample_rate = 16000
        duration = 1
        samples = [0] * (sample_rate * duration)
        audio_bytes = struct.pack(f'<{len(samples)}h', *samples)
        
        # Mock stream.read to return audio chunks
        chunk_size = 1024
        chunks = [audio_bytes[i:i+chunk_size*2] for i in range(0, len(audio_bytes), chunk_size*2)]
        
        mock_stream = MagicMock()
        mock_stream.read.side_effect = chunks
        
        mock_audio = MagicMock()
        mock_audio.open.return_value = mock_stream
        
        with patch('voice_assistant.modules.voice_input_module.PYAUDIO_AVAILABLE', True):
            # Mock pyaudio module
            mock_pa = MagicMock()
            mock_pa.paInt16 = 8  # pyaudio.paInt16 value
            
            with patch.dict('sys.modules', {'pyaudio': mock_pa}):
                with patch.object(VoiceInputModule, '__init__', lambda x: setattr(x, 'audio', mock_audio) or None):
                    module = VoiceInputModule()
                    result = module.capture_microphone_audio(duration=1)
                    
                    assert isinstance(result, AudioData)
                    assert result.sample_rate == 16000
                    assert result.format == 'wav'
                    assert 0.0 <= result.quality_score <= 1.0
    
    def test_capture_microphone_audio_invalid_duration(self):
        """Test microphone capture with invalid duration."""
        module = VoiceInputModule()
        
        # Test duration too short
        with pytest.raises(ValidationError) as exc_info:
            module.capture_microphone_audio(duration=0)
        assert "between 1 and 30 seconds" in str(exc_info.value)
        
        # Test duration too long
        with pytest.raises(ValidationError) as exc_info:
            module.capture_microphone_audio(duration=31)
        assert "between 1 and 30 seconds" in str(exc_info.value)
    
    def test_capture_microphone_audio_not_available(self):
        """Test microphone capture when PyAudio is not available."""
        with patch('voice_assistant.modules.voice_input_module.PYAUDIO_AVAILABLE', False):
            module = VoiceInputModule()
            
            with pytest.raises(AudioProcessingError) as exc_info:
                module.capture_microphone_audio(duration=1)
            assert "not available" in str(exc_info.value).lower()
    
    def test_capture_microphone_audio_access_denied(self):
        """Test microphone capture when access is denied."""
        with patch('voice_assistant.modules.voice_input_module.PYAUDIO_AVAILABLE', True):
            mock_audio = MagicMock()
            mock_audio.open.side_effect = Exception("Permission denied")
            
            with patch.object(VoiceInputModule, '__init__', lambda x: setattr(x, 'audio', mock_audio) or None):
                module = VoiceInputModule()
                
                with pytest.raises(AudioProcessingError) as exc_info:
                    module.capture_microphone_audio(duration=1)
                assert "permission" in str(exc_info.value).lower()


class TestAudioFileLoading:
    """Test audio file loading functionality."""
    
    def test_load_wav_file_success(self):
        """Test successful WAV file loading."""
        # Create a temporary WAV file
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            # Create a simple WAV file
            sample_rate = 16000
            duration = 1
            samples = [0] * (sample_rate * duration)
            
            with wave.open(tmp_path, 'wb') as wav_file:
                wav_file.setnchannels(1)
                wav_file.setsampwidth(2)
                wav_file.setframerate(sample_rate)
                wav_file.writeframes(struct.pack(f'<{len(samples)}h', *samples))
            
            module = VoiceInputModule()
            result = module.load_audio_file(tmp_path)
            
            assert isinstance(result, AudioData)
            assert result.format == 'wav'
            assert result.sample_rate == sample_rate
            assert result.duration == duration
            assert 0.0 <= result.quality_score <= 1.0
        finally:
            try:
                Path(tmp_path).unlink()
            except:
                pass  # Ignore cleanup errors on Windows
    
    def test_load_audio_file_not_found(self):
        """Test loading non-existent audio file."""
        module = VoiceInputModule()
        
        with pytest.raises(AudioProcessingError) as exc_info:
            module.load_audio_file('/nonexistent/path/file.wav')
        assert "not found" in str(exc_info.value).lower()
    
    def test_load_audio_file_unsupported_format(self):
        """Test loading unsupported audio format."""
        with tempfile.NamedTemporaryFile(suffix='.xyz', delete=False) as tmp:
            tmp_path = tmp.name
            tmp.write(b'fake audio data')
        
        try:
            module = VoiceInputModule()
            
            with pytest.raises(AudioProcessingError) as exc_info:
                module.load_audio_file(tmp_path)
            assert "unsupported" in str(exc_info.value).lower()
            assert "xyz" in str(exc_info.value).lower()
        finally:
            Path(tmp_path).unlink()
    
    def test_load_audio_file_invalid_path(self):
        """Test loading with invalid file path."""
        module = VoiceInputModule()
        
        with pytest.raises(ValidationError) as exc_info:
            module.load_audio_file("")
        assert "non-empty string" in str(exc_info.value)
        
        with pytest.raises(ValidationError) as exc_info:
            module.load_audio_file(None)
        assert "non-empty string" in str(exc_info.value)
    
    def test_load_audio_file_mp3_without_pydub(self):
        """Test loading MP3 file when pydub is not available."""
        with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as tmp:
            tmp_path = tmp.name
            tmp.write(b'fake mp3 data')
        
        try:
            with patch('voice_assistant.modules.voice_input_module.PYDUB_AVAILABLE', False):
                module = VoiceInputModule()
                
                with pytest.raises(AudioProcessingError) as exc_info:
                    module.load_audio_file(tmp_path)
                assert "not installed" in str(exc_info.value).lower()
        finally:
            Path(tmp_path).unlink()


class TestAudioFormatValidation:
    """Test audio format validation."""
    
    def test_validate_audio_format_valid(self):
        """Test validation of valid audio data."""
        audio_data = AudioData(
            raw_data=b'\x00' * 32000,  # 1 second of silence
            sample_rate=16000,
            duration=1.0,
            format='wav',
            quality_score=0.8
        )
        
        module = VoiceInputModule()
        result = module.validate_audio_format(audio_data)
        assert result is True
    
    def test_validate_audio_format_unsupported(self):
        """Test validation of unsupported audio format."""
        audio_data = AudioData(
            raw_data=b'\x00' * 32000,
            sample_rate=16000,
            duration=1.0,
            format='xyz',
            quality_score=0.8
        )
        
        module = VoiceInputModule()
        
        with pytest.raises(ValidationError) as exc_info:
            module.validate_audio_format(audio_data)
        assert "unsupported" in str(exc_info.value).lower()
    
    def test_validate_audio_format_too_short(self):
        """Test validation of audio that is too short."""
        audio_data = AudioData(
            raw_data=b'\x00' * 100,
            sample_rate=16000,
            duration=0.1,  # Too short
            format='wav',
            quality_score=0.8
        )
        
        module = VoiceInputModule()
        
        with pytest.raises(ValidationError) as exc_info:
            module.validate_audio_format(audio_data)
        assert "too short" in str(exc_info.value).lower()
    
    def test_validate_audio_format_too_long(self):
        """Test validation of audio that is too long."""
        audio_data = AudioData(
            raw_data=b'\x00' * 10000000,
            sample_rate=16000,
            duration=400.0,  # Too long (> 300 seconds)
            format='wav',
            quality_score=0.8
        )
        
        module = VoiceInputModule()
        
        with pytest.raises(ValidationError) as exc_info:
            module.validate_audio_format(audio_data)
        assert "too long" in str(exc_info.value).lower()
    
    def test_validate_audio_format_invalid_sample_rate(self):
        """Test validation of audio with invalid sample rate."""
        audio_data = AudioData(
            raw_data=b'\x00' * 32000,
            sample_rate=4000,  # Too low
            duration=1.0,
            format='wav',
            quality_score=0.8
        )
        
        module = VoiceInputModule()
        
        with pytest.raises(ValidationError) as exc_info:
            module.validate_audio_format(audio_data)
        assert "out of range" in str(exc_info.value).lower()


class TestAudioQualityAssessment:
    """Test audio quality assessment."""
    
    def test_assess_audio_quality_silent(self):
        """Test quality assessment of silent audio."""
        module = VoiceInputModule()
        
        # Create silent audio (all zeros)
        samples = [0] * 16000
        raw_data = struct.pack(f'<{len(samples)}h', *samples)
        
        quality = module._assess_audio_quality(raw_data)
        assert 0.0 <= quality <= 1.0
        assert quality < 0.5  # Silent audio should have low quality
    
    def test_assess_audio_quality_normal(self):
        """Test quality assessment of normal audio."""
        module = VoiceInputModule()
        
        # Create audio with moderate amplitude
        samples = [5000] * 16000
        raw_data = struct.pack(f'<{len(samples)}h', *samples)
        
        quality = module._assess_audio_quality(raw_data)
        assert 0.0 <= quality <= 1.0
        assert quality > 0.5  # Normal audio should have good quality
    
    def test_assess_audio_quality_loud(self):
        """Test quality assessment of loud audio."""
        module = VoiceInputModule()
        
        # Create loud audio
        samples = [20000] * 16000
        raw_data = struct.pack(f'<{len(samples)}h', *samples)
        
        quality = module._assess_audio_quality(raw_data)
        assert 0.0 <= quality <= 1.0
        assert quality > 0.8  # Loud audio should have high quality
    
    def test_assess_audio_quality_empty(self):
        """Test quality assessment of empty audio."""
        module = VoiceInputModule()
        
        quality = module._assess_audio_quality(b'')
        assert quality == 0.0
    
    def test_assess_audio_quality_invalid_data(self):
        """Test quality assessment with invalid data."""
        module = VoiceInputModule()
        
        # Single byte (not enough for 16-bit sample)
        quality = module._assess_audio_quality(b'\x00')
        assert 0.0 <= quality <= 1.0


class TestAudioDataIntegration:
    """Integration tests for audio data handling."""
    
    def test_audio_data_validation(self):
        """Test AudioData validation."""
        # Valid audio data
        audio_data = AudioData(
            raw_data=b'\x00' * 32000,
            sample_rate=16000,
            duration=1.0,
            format='wav',
            quality_score=0.8
        )
        assert audio_data.validate() is True
        
        # Invalid quality score
        with pytest.raises(ValueError):
            invalid_audio = AudioData(
                raw_data=b'\x00' * 32000,
                sample_rate=16000,
                duration=1.0,
                format='wav',
                quality_score=1.5  # Invalid
            )
            invalid_audio.validate()
    
    def test_supported_formats(self):
        """Test that all supported formats are correctly defined."""
        module = VoiceInputModule()
        
        assert 'wav' in module.SUPPORTED_FORMATS
        assert 'mp3' in module.SUPPORTED_FORMATS
        assert 'flac' in module.SUPPORTED_FORMATS
        assert len(module.SUPPORTED_FORMATS) == 3


class TestErrorHandling:
    """Test error handling and recovery suggestions."""
    
    def test_audio_processing_error_recovery_suggestions(self):
        """Test that AudioProcessingError includes recovery suggestions."""
        error = AudioProcessingError(
            message="Test error",
            details={"test": "data"}
        )
        
        assert len(error.recovery_suggestions) > 0
        assert all(isinstance(s, str) for s in error.recovery_suggestions)
    
    def test_validation_error_recovery_suggestions(self):
        """Test that ValidationError includes recovery suggestions."""
        error = ValidationError(
            message="Test error",
            details={"test": "data"}
        )
        
        assert len(error.recovery_suggestions) > 0
        assert all(isinstance(s, str) for s in error.recovery_suggestions)
    
    def test_error_response_conversion(self):
        """Test conversion of exceptions to ErrorResponse."""
        error = AudioProcessingError(
            message="Test error",
            details={"test": "data"}
        )
        
        error_response = error.to_error_response()
        assert error_response.error_code == "AUDIO_PROCESSING_ERROR"
        assert error_response.message == "Test error"
        assert error_response.details == {"test": "data"}
