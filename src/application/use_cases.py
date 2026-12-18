"""
Application Layer Use Cases.

Use Cases — это оркестраторы бизнес-сценариев.
Они:
1. Получают данные через порты (Repository)
2. Применяют бизнес-правила (валидация, маппинг)
3. Делегируют работу инфраструктуре (AudioConverter)
4. Возвращают результат через DTO (Response)

Разные класссы - для принципа разделения интерфейсов
"""
import logging
from pathlib import Path

from src.core.converter import AudioConverter
from src.core.dto import ConversionParams
from src.core.enums import AudioFormat, Bitrate, Channels
from src.core.exceptions import ConversionError

from .dto import (
    ConvertAudioRequest,
    ConvertAudioResponse,
    ConversionRecordData,
    StatisticsResponse,
)
from .ports import ConversionRepository

logger = logging.getLogger(__name__)


class ConvertAudioUseCase:
    """
    Бизнес-сценарий: Конвертация аудиофайла.

    Алгоритм:
    1. Получить данные из Repository
    2. Сформировать Domain DTO
    3. AudioConverter.convert(params)
    4. Обновить статус записи в Repository
    5. Вернуть ConvertAudioResponse

    Зависимости (внедряются через конструктор):
    - converter: AudioConverter — абстракция над ffmpeg
    - repository: ConversionRepository — абстракция над БД
    """

    def __init__(self, converter: AudioConverter, repository: ConversionRepository) -> None:
        # Dependency Injection: Use Case получает зависимости извне.
        self._converter = converter
        self._repository = repository

    def execute(self, request: ConvertAudioRequest) -> ConvertAudioResponse:
        # Получаем данные записи из Repository
        try:
            record_data: ConversionRecordData = self._repository.get_by_id(request.record_id)
        except Exception as e:
            logger.error(f"Failed to get record {request.record_id}: {e}")
            return ConvertAudioResponse(
                success=False,
                error_message=f"Record not found: {e}",
            )

        # Пути
        input_dir = Path("data/input")
        output_dir = Path("data/output")
        output_dir.mkdir(parents=True, exist_ok=True)

        source_path = input_dir / record_data.input_filename
        output_filename = f"{source_path.stem}_converted.{record_data.target_format}"
        output_path = output_dir / output_filename

        # Domain DTO (ConversionParams)
        try:
            params = ConversionParams(
                source_path=source_path,
                output_path=output_path,
                target_format=AudioFormat(record_data.target_format),
                target_bitrate=Bitrate(record_data.target_bitrate_kbps),
                target_channels=Channels(record_data.target_channels),
            )
        except (ValueError, FileNotFoundError) as e:
            logger.warning(f"Validation error for record {request.record_id}: {e}")
            self._repository.mark_failed(request.record_id, f"Validation error: {e}")
            return ConvertAudioResponse(
                success=False,
                error_message=f"Validation error: {e}",
            )

        # конвертер (Infrastructure Layer)
        try:
            result = self._converter.convert(params)
        except ConversionError as e:
            # Ожидаемая ошибка конвертации (ffmpeg вернул код != 0)
            logger.warning(f"Conversion error for record {request.record_id}: {e}")
            self._repository.mark_failed(request.record_id, str(e))
            return ConvertAudioResponse(
                success=False,
                error_message=str(e),
            )
        except Exception as e:
            # Неожиданная ошибка (например, нет места на диске)
            logger.exception(f"Unexpected error during conversion for record {request.record_id}")
            self._repository.mark_failed(
                request.record_id,
                f"Unexpected error: {e}",
            )
            return ConvertAudioResponse(
                success=False,
                error_message=f"Unexpected error: {e}",
            )

        # статус в Repository
        if result.success:
            output_filename = result.output_path.name
            self._repository.mark_success(request.record_id, output_filename)
            return ConvertAudioResponse(
                success=True,
                output_filename=output_filename,
            )
        else:
            error_msg = result.error_message or "Unknown conversion error"
            self._repository.mark_failed(request.record_id, error_msg)
            return ConvertAudioResponse(
                success=False,
                error_message=error_msg,
            )


class GetStatisticsUseCase:
    """
    Бизнес-сценарий: Получение статистики по конвертациям.

    1. Вызвать Repository.get_statistics()
    2. Вернуть StatisticsResponse
    """

    def __init__(self, repository: ConversionRepository) -> None:
        self._repository = repository

    def execute(self) -> StatisticsResponse:
        statistics = self._repository.get_statistics()
        return StatisticsResponse(statistics=statistics)