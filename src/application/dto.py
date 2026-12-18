"""
Application Layer DTO (Data Transfer Objects).

"""
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ConversionRecordData:
    id: int
    input_filename: str
    input_format: str
    input_bitrate_kbps: int
    input_channels: int
    target_format: str
    target_bitrate_kbps: int
    target_channels: int


@dataclass(frozen=True)
class ConvertAudioRequest:
    """
    Запрос на конвертацию аудио, вход для ConvertAudioUseCase
    """
    record_id: int  # ID записи в БД


@dataclass(frozen=True)
class ConvertAudioResponse:
    """
    Ответ от конвертации, выходн ConvertAudioUseCase
    """
    success: bool
    output_filename: str | None = None
    error_message: str | None = None


@dataclass(frozen=True)
class StatisticsResponse:
    """
    Ответ со статистикой (выходные данные GetStatisticsUseCase).

    """
    statistics: dict[str, int]  # {"PENDING": , "SUCCESS": , "FAILED": , "total": }