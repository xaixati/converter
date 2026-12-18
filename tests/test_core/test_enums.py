import pytest
from src.core.enums import AudioFormat, Bitrate, Channels


def test_audio_format_codec():
    """Проверяем, что каждый формат имеет корректный кодек."""
    assert AudioFormat.MP3.codec == "libmp3lame"
    assert AudioFormat.OGG.codec == "libvorbis"


def test_audio_format_extension():
    """Проверяем, что расширение совпадает со значением."""
    assert AudioFormat.MP3.extension == "mp3"
    assert AudioFormat.OGG.extension == "ogg"


def test_bitrate_bps():
    """Математика: R (bps) = R (kbps) × 1000."""
    assert Bitrate.K128.bps == 128_000
    assert Bitrate.K320.bps == 320_000


def test_channels_ffmpeg_value():
    """Проверяем, что значение для ffmpeg совпадает с числом каналов."""
    assert Channels.MONO.ffmpeg_value == 1
    assert Channels.STEREO.ffmpeg_value == 2