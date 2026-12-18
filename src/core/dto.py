from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from .enums import AudioFormat, Bitrate, Channels


@dataclass(frozen=True)
class AudioSpec:
    """метаданные

    - duration_sec: время T в секундах
    - file_size_bytes: объём данных V в байтах
    - bitrate: R = 8V / T (бит/с) — средняя скорость передачи

    Для PCM (без сжатия):
    R = f_s · n_bits · n_channels

    Например, CD-качество: 44100 Гц × 16 бит × 2 канала = 1411 кбит/с
    """
    format: AudioFormat
    bitrate: Bitrate
    channels: Channels
    duration_sec: float
    file_size_bytes: int

    def __post_init__(self) -> None:
        """Валидация после инициализации."""
        if self.duration_sec < 0:
            raise ValueError("duration_sec must be non-negative")
        if self.file_size_bytes < 0:
            raise ValueError("file_size_bytes must be non-negative")



@dataclass(frozen=True)
class ConversionParams:
    """Параметры конвертации."""
    source_path: Path
    output_path: Path
    target_format: AudioFormat
    target_bitrate: Bitrate
    target_channels: Channels

    def __post_init__(self) -> None:
        if not self.source_path.exists():
            raise FileNotFoundError(f"Source file not found: {self.source_path}")
        if not self.source_path.is_file():
            raise ValueError(f"Source path is not a file: {self.source_path}")

        if self.source_path.resolve() == self.output_path.resolve():
            raise ValueError(
                f"Output path '{self.output_path}' is the same as input path "
                f"'{self.source_path}'. FFmpeg cannot edit files in-place. "
                f"Please choose a different output name."
            )

@dataclass(frozen=True)
class ConversionResult:
    """Результат конвертации."""
    output_path: Path
    input_spec: AudioSpec
    output_spec: AudioSpec
    success: bool
    error_message: Optional[str] = None

    @property
    def compression_ratio(self) -> float:
        """Коэффициент сжатия: V_in / V_out.

        Математически: CR = V_in / V_out = (R_in · T) / (R_out · T) = R_in / R_out

        Пример: 320 kbps → 128 kbps ⇒ CR = 2.5
        """
        if self.output_spec.file_size_bytes == 0:
            return float("inf")
        return self.input_spec.file_size_bytes / self.output_spec.file_size_bytes