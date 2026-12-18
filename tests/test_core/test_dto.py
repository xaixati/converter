import pytest
from pathlib import Path
from src.core.dto import AudioSpec, ConversionParams, ConversionResult
from src.core.enums import AudioFormat, Bitrate, Channels


def test_audio_spec_validation():
    """Проверяем инварианты: duration_sec ≥ 0, file_size_bytes ≥ 0."""
    with pytest.raises(ValueError, match="duration_sec must be non-negative"):
        AudioSpec(
            format=AudioFormat.MP3,
            bitrate=Bitrate.K128,
            channels=Channels.STEREO,
            duration_sec=-1.0,  # Недопустимо
            file_size_bytes=1000,
        )

    with pytest.raises(ValueError, match="file_size_bytes must be non-negative"):
        AudioSpec(
            format=AudioFormat.MP3,
            bitrate=Bitrate.K128,
            channels=Channels.STEREO,
            duration_sec=10.0,
            file_size_bytes=-100,  # Недопустимо
        )


def test_conversion_params_file_not_found(tmp_path: Path):
    """Проверяем Fail Fast: файл должен существовать."""
    non_existent = tmp_path / "nonexistent.mp3"
    output_file = tmp_path / "output.ogg"
    with pytest.raises(FileNotFoundError):
        ConversionParams(
            source_path=non_existent,
            output_path=output_file,
            target_format=AudioFormat.OGG,
            target_bitrate=Bitrate.K128,
            target_channels=Channels.STEREO,
        )


def test_conversion_result_compression_ratio():
    """Математика: CR = V_in / V_out."""
    input_spec = AudioSpec(
        format=AudioFormat.MP3,
        bitrate=Bitrate.K320,
        channels=Channels.STEREO,
        duration_sec=10.0,
        file_size_bytes=400_000,  # 320 kbps × 10 сек / 8
    )
    output_spec = AudioSpec(
        format=AudioFormat.MP3,
        bitrate=Bitrate.K128,
        channels=Channels.STEREO,
        duration_sec=10.0,
        file_size_bytes=160_000,  # 128 kbps × 10 сек / 8
    )
    result = ConversionResult(
        output_path=Path("/tmp/output.mp3"),
        input_spec=input_spec,
        output_spec=output_spec,
        success=True,
    )
    # CR = 400_000 / 160_000 = 2.5
    assert result.compression_ratio == pytest.approx(2.5)