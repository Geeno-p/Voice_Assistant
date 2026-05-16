"""
Unit tests for the Speech Recognition Module.

Tests cover:
- SpeechRecognizer initialization
- Audio transcription with confidence scoring
- Quality validation for transcription results
- Retry logic for handling recognition errors
- Language support and configuration
- Error handling for various failure scenarios

Requirements: 2.1, 2.2, 2.3
"""

import pytest
import struct
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime

import speech_recognition as sr

from voice_assistant.modules.speech_recognition_module import (
    SpeechRecognizer,
    RecognitionConfig
)
from voice_assistant.core.models import AudioData, TranscriptionResult
from voice_assistant.core.exceptions import (
    RecognitionError,
    ValidationError,
    NetworkError,
    TimeoutError as VoiceTimeoutError
)


class TestSpeechRecognizerInit:
    """Test SpeechRecognizer initialization."""
    
    def test_init_with_default_config(self):
        """Test initialization with default configuration."""
        recognizer = SpeechRecognizer()
        
        assert recognizer.recognizer is not None
        assert recognizer.config.language == "en-US"
        assert recognizer.config.max_retries == 3
        assert recognizer.config.confidence_threshold == 0.7
        assert recognizer.last_confidence == 0.0
    
    def test_init_with_custom_config(self):
        """Test initialization with custom configuration."""
        config = RecognitionConfig(
            language="es-ES",
            max_retries=5,
            confidence_threshold=0.8
        )
        
        recognizer = SpeechRecognizer(config=config)
        
        assert recognizer.config.language == "es-ES"
        assert recognizer.config.max_retries == 5
        assert recognizer.config.confidence_threshold == 0.8
    
    def test_init_recognizer_failure(self):
        """Test initialization when speech_recognition fails."""
        with patch('voice_assistant.modules.speech_recognition_module.sr.Recognizer') as mock_recognizer:
            mock_recognizer.side_effect = Exception("Failed to initialize")
            
            with pytest.raises(RecognitionError) as exc_info:
                SpeechRecognizer()
            
            assert "Failed to initialize" in str(exc_info.value)


class TestTranscribeAudio:
    """Test audio transcription functionality."""
    
    def _create_test_audio(self, duration: float = 1.0) -> AudioData:
        """Helper to create test AudioData."""
        sample_rate = 16000
        num_samples = int(sample_rate * duration)
        samples = [5000] * num_samples
        raw_data = struct.pack(f'<{len(samples)}h', *samples)
        
        return AudioData(
            raw_data=raw_data,
            sample_rate=sample_rate,
            duration=duration,
            format='wav',
            quality_score=0.8
        )
    
    def test_transcribe_audio_success(self):
        """Test successful audio transcription."""
        audio_data = self._create_test_audio()
        
        recognizer = SpeechRecognizer()
        
        # Mock the recognizer
        with patch.object(recognizer.recognizer, 'recognize_google') as mock_recognize:
            mock_recognize.return_value = [
                {
                    'transcript': 'hello world',
                    'confidence': 0.95
                }
            ]
            
            result = recognizer.transcribe_audio(audio_data)
            
            assert isinstance(result, TranscriptionResult)
            assert result.text == 'hello world'
            assert result.confidence == 0.95
            assert result.language == 'en-US'
            assert result.processing_time > 0
            assert recognizer.last_confidence == 0.95
    
    def test_transcribe_audio_with_custom_language(self):
        """Test transcription with custom language."""
        audio_data = self._create_test_audio()
        
        recognizer = SpeechRecognizer()
        
        with patch.object(recognizer.recognizer, 'recognize_google') as mock_recognize:
            mock_recognize.return_value = [
                {
                    'transcript': 'hola mundo',
                    'confidence': 0.92
                }
            ]
            
            result = recognizer.transcribe_audio(audio_data, language='es-ES')
            
            assert result.text == 'hola mundo'
            assert result.language == 'es-ES'
            mock_recognize.assert_called_once()
            call_args = mock_recognize.call_args
            assert call_args[1]['language'] == 'es-ES'
    
    def test_transcribe_audio_invalid_input(self):
        """Test transcription with invalid input."""
        recognizer = SpeechRecognizer()
        
        # Test with non-AudioData object
        with pytest.raises(ValidationError) as exc_info:
            recognizer.transcribe_audio("not audio data")
        assert "AudioData instance" in str(exc_info.value)
        
        # Test with None
        with pytest.raises(ValidationError):
            recognizer.transcribe_audio(None)
    
    def test_transcribe_audio_invalid_language(self):
        """Test transcription with invalid language code."""
        audio_data = self._create_test_audio()
        recognizer = SpeechRecognizer()
        
        with pytest.raises(ValidationError) as exc_info:
            recognizer.transcribe_audio(audio_data, language='invalid-language-code')
        assert "Invalid language code" in str(exc_info.value)
    
    def test_transcribe_audio_low_quality_warning(self):
        """Test that low quality audio generates warning."""
        # Create low quality audio
        sample_rate = 16000
        num_samples = int(sample_rate * 1.0)
        samples = [100] * num_samples  # Very low amplitude
        raw_data = struct.pack(f'<{len(samples)}h', *samples)
        
        audio_data = AudioData(
            raw_data=raw_data,
            sample_rate=sample_rate,
            duration=1.0,
            format='wav',
            quality_score=0.2  # Low quality
        )
        
        recognizer = SpeechRecognizer()
        
        with patch.object(recognizer.recognizer, 'recognize_google') as mock_recognize:
            mock_recognize.return_value = [
                {
                    'transcript': 'test',
                    'confidence': 0.5
                }
            ]
            
            result = recognizer.transcribe_audio(audio_data)
            
            # Should still work but with warning
            assert result.text == 'test'
    
    def test_transcribe_audio_unknown_value_error(self):
        """Test handling of UnknownValueError (audio not understood)."""
        audio_data = self._create_test_audio()
        recognizer = SpeechRecognizer(config=RecognitionConfig(max_retries=1))
        
        with patch.object(recognizer.recognizer, 'recognize_google') as mock_recognize:
            mock_recognize.side_effect = sr.UnknownValueError()
            
            with pytest.raises(RecognitionError) as exc_info:
                recognizer.transcribe_audio(audio_data)
            
            assert "Speech recognition failed" in str(exc_info.value)
    
    def test_transcribe_audio_request_error_network(self):
        """Test handling of network errors."""
        audio_data = self._create_test_audio()
        recognizer = SpeechRecognizer(config=RecognitionConfig(max_retries=1))
        
        with patch.object(recognizer.recognizer, 'recognize_google') as mock_recognize:
            mock_recognize.side_effect = sr.RequestError("Connection refused")
            
            with pytest.raises(NetworkError) as exc_info:
                recognizer.transcribe_audio(audio_data)
            
            assert "Network connectivity error" in str(exc_info.value)
    
    def test_transcribe_audio_request_error_api(self):
        """Test handling of API errors."""
        audio_data = self._create_test_audio()
        recognizer = SpeechRecognizer(config=RecognitionConfig(max_retries=1))
        
        with patch.object(recognizer.recognizer, 'recognize_google') as mock_recognize:
            mock_recognize.side_effect = sr.RequestError("API Error")
            
            with pytest.raises(RecognitionError) as exc_info:
                recognizer.transcribe_audio(audio_data)
            
            assert "Speech recognition failed" in str(exc_info.value)
    
    def test_transcribe_audio_timeout_error(self):
        """Test handling of timeout errors."""
        audio_data = self._create_test_audio()
        recognizer = SpeechRecognizer(config=RecognitionConfig(max_retries=1))
        
        with patch.object(recognizer.recognizer, 'recognize_google') as mock_recognize:
            mock_recognize.side_effect = Exception("Request timed out")
            
            with pytest.raises(VoiceTimeoutError) as exc_info:
                recognizer.transcribe_audio(audio_data)
            
            assert "timed out" in str(exc_info.value).lower()
    
    def test_transcribe_audio_retry_logic(self):
        """Test retry logic on transient failures."""
        audio_data = self._create_test_audio()
        recognizer = SpeechRecognizer(config=RecognitionConfig(max_retries=3))
        
        with patch.object(recognizer.recognizer, 'recognize_google') as mock_recognize:
            # Fail twice, succeed on third attempt
            mock_recognize.side_effect = [
                sr.UnknownValueError(),
                sr.UnknownValueError(),
                [{'transcript': 'success', 'confidence': 0.9}]
            ]
            
            result = recognizer.transcribe_audio(audio_data)
            
            assert result.text == 'success'
            assert mock_recognize.call_count == 3
    
    def test_transcribe_audio_empty_result(self):
        """Test handling of empty transcription result."""
        audio_data = self._create_test_audio()
        recognizer = SpeechRecognizer(config=RecognitionConfig(max_retries=1))
        
        with patch.object(recognizer.recognizer, 'recognize_google') as mock_recognize:
            mock_recognize.return_value = [
                {
                    'transcript': '',  # Empty
                    'confidence': 0.0
                }
            ]
            
            with pytest.raises(RecognitionError) as exc_info:
                recognizer.transcribe_audio(audio_data)
            
            assert "Empty transcription" in str(exc_info.value)
    
    def test_transcribe_audio_low_confidence(self):
        """Test transcription with confidence below threshold."""
        audio_data = self._create_test_audio()
        recognizer = SpeechRecognizer(config=RecognitionConfig(confidence_threshold=0.8))
        
        with patch.object(recognizer.recognizer, 'recognize_google') as mock_recognize:
            mock_recognize.return_value = [
                {
                    'transcript': 'unclear',
                    'confidence': 0.5  # Below threshold
                }
            ]
            
            # Should still return result but with warning
            result = recognizer.transcribe_audio(audio_data)
            
            assert result.text == 'unclear'
            assert result.confidence == 0.5


class TestGetConfidenceScore:
    """Test confidence score retrieval."""
    
    def test_get_confidence_score_initial(self):
        """Test initial confidence score is 0.0."""
        recognizer = SpeechRecognizer()
        assert recognizer.get_confidence_score() == 0.0
    
    def test_get_confidence_score_after_transcription(self):
        """Test confidence score after transcription."""
        audio_data = AudioData(
            raw_data=b'\x00' * 32000,
            sample_rate=16000,
            duration=1.0,
            format='wav',
            quality_score=0.8
        )
        
        recognizer = SpeechRecognizer()
        
        with patch.object(recognizer.recognizer, 'recognize_google') as mock_recognize:
            mock_recognize.return_value = [
                {
                    'transcript': 'test',
                    'confidence': 0.87
                }
            ]
            
            recognizer.transcribe_audio(audio_data)
            
            assert recognizer.get_confidence_score() == 0.87


class TestSetLanguage:
    """Test language configuration."""
    
    def test_set_language_valid(self):
        """Test setting valid language code."""
        recognizer = SpeechRecognizer()
        
        recognizer.set_language('es-ES')
        assert recognizer.config.language == 'es-ES'
        
        recognizer.set_language('fr-FR')
        assert recognizer.config.language == 'fr-FR'
        
        recognizer.set_language('en')
        assert recognizer.config.language == 'en'
    
    def test_set_language_invalid(self):
        """Test setting invalid language code."""
        recognizer = SpeechRecognizer()
        
        with pytest.raises(ValidationError) as exc_info:
            recognizer.set_language('invalid-language-code')
        assert "Invalid language code" in str(exc_info.value)
        
        with pytest.raises(ValidationError):
            recognizer.set_language('')
        
        with pytest.raises(ValidationError):
            recognizer.set_language(None)


class TestSetConfidenceThreshold:
    """Test confidence threshold configuration."""
    
    def test_set_confidence_threshold_valid(self):
        """Test setting valid confidence threshold."""
        recognizer = SpeechRecognizer()
        
        recognizer.set_confidence_threshold(0.5)
        assert recognizer.config.confidence_threshold == 0.5
        
        recognizer.set_confidence_threshold(0.0)
        assert recognizer.config.confidence_threshold == 0.0
        
        recognizer.set_confidence_threshold(1.0)
        assert recognizer.config.confidence_threshold == 1.0
    
    def test_set_confidence_threshold_invalid(self):
        """Test setting invalid confidence threshold."""
        recognizer = SpeechRecognizer()
        
        with pytest.raises(ValidationError) as exc_info:
            recognizer.set_confidence_threshold(-0.1)
        assert "between 0.0 and 1.0" in str(exc_info.value)
        
        with pytest.raises(ValidationError):
            recognizer.set_confidence_threshold(1.5)


class TestSetMaxRetries:
    """Test max retries configuration."""
    
    def test_set_max_retries_valid(self):
        """Test setting valid max retries."""
        recognizer = SpeechRecognizer()
        
        recognizer.set_max_retries(1)
        assert recognizer.config.max_retries == 1
        
        recognizer.set_max_retries(5)
        assert recognizer.config.max_retries == 5
        
        recognizer.set_max_retries(10)
        assert recognizer.config.max_retries == 10
    
    def test_set_max_retries_invalid(self):
        """Test setting invalid max retries."""
        recognizer = SpeechRecognizer()
        
        with pytest.raises(ValidationError) as exc_info:
            recognizer.set_max_retries(0)
        assert "between 1 and 10" in str(exc_info.value)
        
        with pytest.raises(ValidationError):
            recognizer.set_max_retries(11)


class TestLanguageCodeValidation:
    """Test language code validation."""
    
    def test_valid_language_codes(self):
        """Test validation of valid language codes."""
        recognizer = SpeechRecognizer()
        
        valid_codes = [
            'en',
            'en-US',
            'es',
            'es-ES',
            'fr-FR',
            'de-DE',
            'ja-JP',
            'zh-CN'
        ]
        
        for code in valid_codes:
            assert recognizer._is_valid_language_code(code) is True
    
    def test_invalid_language_codes(self):
        """Test validation of invalid language codes."""
        recognizer = SpeechRecognizer()
        
        invalid_codes = [
            '',
            None,
            'invalid-language-code',
            'en-US-extra',
            'E',
            'EN-us',  # Wrong case
            'en-U',   # Wrong region format
            '12-US',  # Numbers
            'en-123'  # Numbers in region
        ]
        
        for code in invalid_codes:
            assert recognizer._is_valid_language_code(code) is False


class TestAudioConversion:
    """Test audio data conversion."""
    
    def test_convert_to_sr_audio_success(self):
        """Test successful conversion to sr.AudioData."""
        audio_data = AudioData(
            raw_data=b'\x00' * 32000,
            sample_rate=16000,
            duration=1.0,
            format='wav',
            quality_score=0.8
        )
        
        recognizer = SpeechRecognizer()
        sr_audio = recognizer._convert_to_sr_audio(audio_data)
        
        assert isinstance(sr_audio, sr.AudioData)
        assert sr_audio.sample_rate == 16000
        assert sr_audio.sample_width == 2
    
    def test_convert_to_sr_audio_failure(self):
        """Test conversion failure."""
        audio_data = AudioData(
            raw_data=b'\x00' * 32000,
            sample_rate=16000,
            duration=1.0,
            format='wav',
            quality_score=0.8
        )
        
        recognizer = SpeechRecognizer()
        
        # Mock sr.AudioData to raise exception
        with patch('voice_assistant.modules.speech_recognition_module.sr.AudioData') as mock_audio:
            mock_audio.side_effect = Exception("Conversion failed")
            
            with pytest.raises(RecognitionError) as exc_info:
                recognizer._convert_to_sr_audio(audio_data)
            
            assert "Failed to convert audio data format" in str(exc_info.value)


class TestRecognitionConfig:
    """Test RecognitionConfig dataclass."""
    
    def test_default_config(self):
        """Test default configuration values."""
        config = RecognitionConfig()
        
        assert config.language == "en-US"
        assert config.max_retries == 3
        assert config.retry_delay == 1.0
        assert config.confidence_threshold == 0.7
        assert config.timeout == 10.0
        assert config.energy_threshold == 4000
    
    def test_custom_config(self):
        """Test custom configuration values."""
        config = RecognitionConfig(
            language="es-ES",
            max_retries=5,
            retry_delay=2.0,
            confidence_threshold=0.8,
            timeout=15.0,
            energy_threshold=5000
        )
        
        assert config.language == "es-ES"
        assert config.max_retries == 5
        assert config.retry_delay == 2.0
        assert config.confidence_threshold == 0.8
        assert config.timeout == 15.0
        assert config.energy_threshold == 5000


class TestErrorRecovery:
    """Test error recovery suggestions."""
    
    def test_recognition_error_suggestions(self):
        """Test that RecognitionError includes recovery suggestions."""
        error = RecognitionError(
            message="Test error",
            details={"test": "data"}
        )
        
        assert len(error.recovery_suggestions) > 0
        assert all(isinstance(s, str) for s in error.recovery_suggestions)
    
    def test_network_error_suggestions(self):
        """Test that NetworkError includes recovery suggestions."""
        error = NetworkError(
            message="Test error",
            details={"test": "data"}
        )
        
        assert len(error.recovery_suggestions) > 0
        assert all(isinstance(s, str) for s in error.recovery_suggestions)
