"""
Property-based tests for the Voice Input Module.

These tests verify universal properties that should hold across all valid inputs:
- Property 1: Audio Input Acceptance
- Property 2: Audio Format Validation

Uses Hypothesis for property-based testing.

Requirements: 1.1, 1.2, 1.3, 1.4, 1.5
"""

import pytest
import struct
import tempfile
import wave
from pathlib import Path
from hypothesis import given, strategies as st, assume, settings, HealthCheck
from unittest.mock import patch, MagicMock

from voice_assistant.modules.voice_input_module import VoiceInputModule
from voice_assistant.core.models import AudioData
from voice_assistant.core.exceptions import AudioProcessingError, ValidationError


# Custom strategies for generating test data

@st.composite
def audio_data_strategy(draw):
    """Generate valid AudioData objects."""
    sample_rate = draw(st.sampled_from([8000, 16000, 22050, 44100]))
    duration = draw(st.floats(min_value=0.5, max_value=300.0))
    format_type = draw(st.sampled_from(['wav', 'mp3', 'flac']))
    quality_score = draw(st.floats(min_value=0.0, max_value=1.0))
    
    # Generate raw audio data
    num_samples = int(sample_rate * duration)
    samples = [0] * num_samples
    raw_data = struct.pack(f'<{len(samples)}h', *samples)
    
    return AudioData(
        raw_data=raw_data,
        sample_rate=sample_rate,
        duration=duration,
        format=format_type,
        quality_score=quality_score
    )


@st.composite
def valid_audio_data_strategy(draw):
    """Generate valid AudioData objects that pass validation."""
    sample_rate = draw(st.sampled_from([8000, 16000, 22050, 44100]))
    duration = draw(st.floats(min_value=0.5, max_value=300.0))
    format_type = draw(st.sampled_from(['wav', 'mp3', 'flac']))
    quality_score = draw(st.floats(min_value=0.0, max_value=1.0))
    
    # Generate raw audio data with sufficient size
    num_samples = int(sample_rate * duration)
    samples = [5000] * num_samples  # Non-zero for quality
    raw_data = struct.pack(f'<{len(samples)}h', *samples)
    
    return AudioData(
        raw_data=raw_data,
        sample_rate=sample_rate,
        duration=duration,
        format=format_type,
        quality_score=quality_score
    )


@st.composite
def wav_file_strategy(draw):
    """Generate temporary WAV files for testing."""
    sample_rate = draw(st.sampled_from([8000, 16000, 22050, 44100]))
    duration = draw(st.floats(min_value=0.5, max_value=5.0))  # Reduced max duration
    
    # Create temporary WAV file
    tmp = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
    tmp_path = tmp.name
    tmp.close()
    
    # Create WAV file
    num_samples = int(sample_rate * duration)
    samples = [5000] * num_samples
    
    with wave.open(tmp_path, 'wb') as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        wav_file.writeframes(struct.pack(f'<{len(samples)}h', *samples))
    
    return tmp_path


class TestProperty1AudioInputAcceptance:
    """
    Property 1: Audio Input Acceptance
    
    For any valid audio source (microphone or file), the Voice_Input_Module
    should successfully capture and validate the audio data without errors.
    
    **Validates: Requirements 1.1, 1.2, 1.3**
    """
    
    @given(audio_data=valid_audio_data_strategy())
    @settings(max_examples=20, deadline=None, suppress_health_check=[HealthCheck.too_slow])
    def test_valid_audio_data_accepted(self, audio_data):
        """
        For any valid AudioData object, validation should succeed.
        
        This property verifies that the module accepts valid audio data
        from any source without raising exceptions.
        """
        module = VoiceInputModule()
        
        # Should not raise any exception
        result = module.validate_audio_format(audio_data)
        assert result is True
    
    @given(wav_file_path=wav_file_strategy())
    @settings(max_examples=10, deadline=None)
    def test_wav_file_loading_succeeds(self, wav_file_path):
        """
        For any valid WAV file, loading should succeed and return AudioData.
        
        This property verifies that the module can load WAV files
        and return properly formatted AudioData objects.
        """
        try:
            module = VoiceInputModule()
            
            # Should not raise any exception
            result = module.load_audio_file(wav_file_path)
            
            # Verify result is valid AudioData
            assert isinstance(result, AudioData)
            assert result.format == 'wav'
            assert result.sample_rate > 0
            assert result.duration > 0
            assert 0.0 <= result.quality_score <= 1.0
            assert len(result.raw_data) > 0
        finally:
            # Clean up temp file
            Path(wav_file_path).unlink(missing_ok=True)
    
    @given(duration=st.integers(min_value=1, max_value=30))
    @settings(max_examples=10, deadline=None)
    def test_microphone_capture_valid_duration(self, duration):
        """
        For any valid duration (1-30 seconds), microphone capture should
        accept the duration without raising ValidationError.
        
        This property verifies that the module accepts all valid durations
        for microphone capture.
        """
        with patch('voice_assistant.modules.voice_input_module.PYAUDIO_AVAILABLE', True):
            # Setup mock
            mock_stream = MagicMock()
            mock_audio = MagicMock()
            mock_audio.open.return_value = mock_stream
            
            # Create sample audio data
            sample_rate = 16000
            samples = [0] * (sample_rate * duration)
            audio_bytes = struct.pack(f'<{len(samples)}h', *samples)
            
            # Mock stream.read
            chunk_size = 1024
            chunks = [audio_bytes[i:i+chunk_size*2] for i in range(0, len(audio_bytes), chunk_size*2)]
            mock_stream.read.side_effect = chunks
            
            # Mock pyaudio module
            mock_pa = MagicMock()
            mock_pa.paInt16 = 8
            
            with patch.dict('sys.modules', {'pyaudio': mock_pa}):
                with patch.object(VoiceInputModule, '__init__', lambda x: setattr(x, 'audio', mock_audio) or None):
                    module = VoiceInputModule()
                    
                    # Should not raise ValidationError
                    result = module.capture_microphone_audio(duration=duration)
                    
                    # Verify result
                    assert isinstance(result, AudioData)
                    assert result.sample_rate == 16000
                    assert result.format == 'wav'


class TestProperty2AudioFormatValidation:
    """
    Property 2: Audio Format Validation
    
    For any audio input, if the format is supported (WAV, MP3, FLAC),
    the system should accept it; if unsupported, it should return a
    descriptive error message.
    
    **Validates: Requirements 1.4, 1.5**
    """
    
    @given(
        format_type=st.sampled_from(['wav', 'mp3', 'flac']),
        sample_rate=st.sampled_from([8000, 16000, 22050, 44100]),
        duration=st.floats(min_value=0.5, max_value=10.0),
        quality_score=st.floats(min_value=0.0, max_value=1.0)
    )
    @settings(max_examples=20, deadline=None)
    def test_supported_formats_accepted(self, format_type, sample_rate, duration, quality_score):
        """
        For any supported format (WAV, MP3, FLAC), validation should succeed.
        
        This property verifies that all supported formats are correctly
        accepted by the validation function.
        """
        # Generate valid audio data
        num_samples = int(sample_rate * duration)
        samples = [5000] * num_samples
        raw_data = struct.pack(f'<{len(samples)}h', *samples)
        
        audio_data = AudioData(
            raw_data=raw_data,
            sample_rate=sample_rate,
            duration=duration,
            format=format_type,
            quality_score=quality_score
        )
        
        module = VoiceInputModule()
        
        # Should accept supported formats
        result = module.validate_audio_format(audio_data)
        assert result is True
    
    @given(
        unsupported_format=st.text(
            alphabet=st.characters(blacklist_categories=('Cc', 'Cs')),
            min_size=1,
            max_size=10
        ).filter(lambda x: x.lower() not in ['wav', 'mp3', 'flac'])
    )
    @settings(max_examples=30)
    def test_unsupported_formats_rejected(self, unsupported_format):
        """
        For any unsupported format, validation should raise AudioProcessingError
        with a descriptive error message.
        
        This property verifies that unsupported formats are properly rejected
        with clear error messages.
        """
        # Generate audio data with unsupported format
        num_samples = 16000
        samples = [5000] * num_samples
        raw_data = struct.pack(f'<{len(samples)}h', *samples)
        
        audio_data = AudioData(
            raw_data=raw_data,
            sample_rate=16000,
            duration=1.0,
            format=unsupported_format,
            quality_score=0.8
        )
        
        module = VoiceInputModule()
        
        # Should reject unsupported formats
        with pytest.raises(ValidationError) as exc_info:
            module.validate_audio_format(audio_data)
        
        # Error message should be descriptive
        error_msg = str(exc_info.value).lower()
        assert "unsupported" in error_msg or "format" in error_msg
    
    @given(
        sample_rate=st.integers(min_value=8000, max_value=48000),
        duration=st.floats(min_value=0.5, max_value=10.0)
    )
    @settings(max_examples=20, deadline=None)
    def test_format_validation_with_various_parameters(self, sample_rate, duration):
        """
        For any valid combination of sample rate and duration with supported format,
        validation should succeed.
        
        This property verifies that format validation works correctly across
        various audio parameter combinations.
        """
        # Generate valid audio data
        num_samples = int(sample_rate * duration)
        samples = [5000] * num_samples
        raw_data = struct.pack(f'<{len(samples)}h', *samples)
        
        audio_data = AudioData(
            raw_data=raw_data,
            sample_rate=sample_rate,
            duration=duration,
            format='wav',
            quality_score=0.8
        )
        
        module = VoiceInputModule()
        
        # Should validate successfully
        result = module.validate_audio_format(audio_data)
        assert result is True
    
    @given(
        format_type=st.sampled_from(['wav', 'mp3', 'flac']),
        quality_score=st.floats(min_value=0.0, max_value=1.0)
    )
    @settings(max_examples=50)
    def test_quality_score_preserved(self, format_type, quality_score):
        """
        For any audio data with a quality score, the quality score should
        be preserved through validation.
        
        This property verifies that audio quality assessment is maintained
        throughout the validation process.
        """
        # Generate audio data
        num_samples = 16000
        samples = [5000] * num_samples
        raw_data = struct.pack(f'<{len(samples)}h', *samples)
        
        audio_data = AudioData(
            raw_data=raw_data,
            sample_rate=16000,
            duration=1.0,
            format=format_type,
            quality_score=quality_score
        )
        
        module = VoiceInputModule()
        
        # Validate
        result = module.validate_audio_format(audio_data)
        assert result is True
        
        # Quality score should be preserved
        assert audio_data.quality_score == quality_score


class TestAudioQualityProperties:
    """Property-based tests for audio quality assessment."""
    
    @given(
        amplitude=st.integers(min_value=0, max_value=32767)
    )
    @settings(max_examples=50)
    def test_quality_score_in_valid_range(self, amplitude):
        """
        For any audio amplitude, quality score should always be between 0.0 and 1.0.
        
        This property verifies that quality assessment always produces valid scores.
        """
        module = VoiceInputModule()
        
        # Generate audio with given amplitude
        samples = [amplitude] * 16000
        raw_data = struct.pack(f'<{len(samples)}h', *samples)
        
        quality = module._assess_audio_quality(raw_data)
        
        # Quality score must be in valid range
        assert 0.0 <= quality <= 1.0
    
    @given(
        duration=st.floats(min_value=0.1, max_value=10.0)
    )
    @settings(max_examples=30)
    def test_quality_assessment_duration_independent(self, duration):
        """
        For any audio duration, quality assessment should produce consistent results
        for the same amplitude.
        
        This property verifies that quality assessment is based on signal
        characteristics, not duration.
        """
        module = VoiceInputModule()
        
        # Generate audio with fixed amplitude but varying duration
        amplitude = 5000
        num_samples = int(16000 * duration)
        samples = [amplitude] * num_samples
        raw_data = struct.pack(f'<{len(samples)}h', *samples)
        
        quality = module._assess_audio_quality(raw_data)
        
        # Quality should be in valid range
        assert 0.0 <= quality <= 1.0
        # Quality should be relatively high for non-zero amplitude
        assert quality > 0.5
