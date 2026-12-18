import pytest
import subprocess
from pathlib import Path

from src.core.converter import AudioConverter
from src.core.dto import ConversionParams
from src.core.enums import AudioFormat, Bitrate, Channels
from src.infrastructure.ffmpeg_converter import FFmpegConverter


@pytest.fixture
def converter() -> AudioConverter:
    return FFmpegConverter()


@pytest.fixture
def sample_mp3(tmp_path: Path) -> Path:
    """Создать тестовый MP3 файл через ffmpeg."""
    file_path = tmp_path / "test.mp3"
    cmd = [
        "ffmpeg",
        "-y",
        "-f", "lavfi",
        "-i", "sine=frequency=440:duration=1",  # 1 секунда синусоиды
        "-b:a", "128k",
        str(file_path),
    ]
    subprocess.run(cmd, capture_output=True, check=True)
    return file_path


def test_convert_mp3_to_ogg(converter: AudioConverter, sample_mp3: Path, tmp_path: Path) -> None:
    output_path = tmp_path / "output.ogg"
    params = ConversionParams(
        source_path=sample_mp3,
        output_path=output_path,
        target_format=AudioFormat.OGG,
        target_bitrate=Bitrate.K128,
        target_channels=Channels.STEREO,
    )

    result = converter.convert(params)

    assert result.success
    assert result.output_path.suffix == ".ogg"
    assert result.output_spec.format == AudioFormat.OGG
    assert result.output_spec.bitrate == Bitrate.K128


def test_convert_stereo_to_mono(converter: AudioConverter, sample_mp3: Path, tmp_path: Path) -> None:
    output_path = tmp_path / "output.mp3"
    params = ConversionParams(
        source_path=sample_mp3,
        output_path=output_path,
        target_format=AudioFormat.MP3,
        target_bitrate=Bitrate.K128,
        target_channels=Channels.MONO,
    )

    result = converter.convert(params)

    assert result.success
    assert result.output_spec.channels == Channels.MONO