import json
import subprocess
from pathlib import Path

from src.core.dto import AudioSpec, ConversionParams, ConversionResult
from src.core.enums import AudioFormat, Bitrate, Channels
from src.core.exceptions import FFmpegExecutionError


class FFmpegConverter():
    """Реализация AudioConverter на основе ffmpeg.

    ffmpeg декодирует аудио в PCM
    """

    def __init__(self, ffmpeg_path: str = "ffmpeg", ffprobe_path: str = "ffprobe") -> None:
        self.ffmpeg_path = ffmpeg_path
        self.ffprobe_path = ffprobe_path

    def probe(self, file_path: Path) -> AudioSpec:
        """Получить метаданные аудиофайла через ffprobe."""
        return self._get_audio_spec(file_path)

    def convert(self, params: ConversionParams) -> ConversionResult:
        """Конвертировать аудиофайл."""
        input_spec = self.probe(params.source_path)
        output_path = params.output_path

        cmd = self._build_ffmpeg_command(params, output_path)

        try:
            self._run_ffmpeg(cmd)
        except subprocess.CalledProcessError as e:
            return ConversionResult(
                output_path=output_path,
                input_spec=input_spec,
                output_spec=input_spec,
                success=False,
                error_message=f"ffmpeg failed: {e.stderr}",
            )

        output_spec = self.probe(output_path)

        return ConversionResult(
            output_path=output_path,
            input_spec=input_spec,
            output_spec=output_spec,
            success=True,
            error_message=None,
        )

    def _get_audio_spec(self, file_path: Path) -> AudioSpec:
        """Внутренний метод для парсинга вывода ffprobe."""
        cmd = [
            self.ffprobe_path,
            "-v", "quiet",
            "-print_format", "json",
            "-show_format",
            "-show_streams",
            str(file_path),
        ]

        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",  # для файлов в нестандартной кодировке
            errors="replace",  # замена невалидных байтов в кодировке на ?
            check=True,
        )
        data = json.loads(result.stdout)

        format_info = data["format"]
        audio_stream = next(
            (s for s in data["streams"] if s["codec_type"] == "audio"),
            None,
        )

        if audio_stream is None:
            raise ValueError(f"No audio stream found in {file_path}")

        format_name = format_info["format_name"].split(",")[0]
        audio_format = AudioFormat.MP3 if "mp3" in format_name else AudioFormat.OGG

        bitrate_bps = int(
            audio_stream.get("bit_rate")
            or format_info.get("bit_rate")
            or (int(format_info["size"]) * 8 / float(format_info["duration"]))
        )
        bitrate_kbps = max(32, bitrate_bps // 1000)
        bitrate = Bitrate(bitrate_kbps)

        channels = Channels(audio_stream["channels"])
        duration_sec = float(format_info["duration"])
        file_size_bytes = int(format_info["size"])

        return AudioSpec(
            format=audio_format,
            bitrate=bitrate,
            channels=channels,
            duration_sec=duration_sec,
            file_size_bytes=file_size_bytes,
        )

    def _build_ffmpeg_command(self, params: ConversionParams, output_path: Path) -> list[str]:
        """Построить команду ffmpeg."""
        cmd = [
            self.ffmpeg_path,
            "-hide_banner",
            "-i", str(params.source_path),
        ]

        target_bitrate_str = f"{params.target_bitrate.value}k"

        if params.target_format == AudioFormat.OGG:
            cmd.extend(["-c:a", "libvorbis", "-b:a", target_bitrate_str])
        else:
            cmd.extend(["-c:a", "libmp3lame", "-b:a", target_bitrate_str])

        cmd.extend([
            "-ac", str(params.target_channels.ffmpeg_value),
            "-ar", "44100",
            "-y",
            str(output_path),
        ])

        return cmd

    def _run_ffmpeg(self, cmd: list[str]) -> None:
        subprocess.run(cmd, capture_output=True, text=True, check=True)