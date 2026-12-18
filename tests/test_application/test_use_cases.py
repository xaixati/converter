"""
Unit-тесты для Application Layer (Use Cases).

Цель: Проверить логику оркестрации без реальных вызовов БД и ffmpeg.
Инструмент: unittest.mock.MagicMock (структурно удовлетворяет Protocol).
"""
import pytest
from pathlib import Path
from unittest.mock import MagicMock, call, patch

from src.application.dto import (
    ConvertAudioRequest,
    ConvertAudioResponse,
    ConversionRecordData,
    StatisticsResponse,
)
from src.application.ports import ConversionRepository
from src.application.use_cases import ConvertAudioUseCase, GetStatisticsUseCase
from src.core.dto import ConversionParams, ConversionResult
from src.core.enums import AudioFormat, Bitrate, Channels
from src.core.exceptions import ConversionError


# ==============================================================================
# FIXTURES (Подготовка данных и моков)
# ==============================================================================

@pytest.fixture
def mock_repository() -> MagicMock:
    """
    Создаёт мок-репозиторий.
    Благодаря структурной типизации (Protocol), MagicMock автоматически
    считается валидной реализацией ConversionRepository, если мы настроим
    нужные методы. Явного наследования нет.
    """
    repo = MagicMock(spec=ConversionRepository)
    return repo


@pytest.fixture
def mock_converter() -> MagicMock:
    """Создаёт мок-конвертер (аналогично, удовлетворяет AudioConverter Protocol)."""
    converter = MagicMock()
    return converter


@pytest.fixture
def sample_record_data() -> ConversionRecordData:
    """Типичные данные записи, которые возвращает Repository."""
    return ConversionRecordData(
        id=1,
        input_filename="test_audio.mp3",
        input_format="mp3",
        input_bitrate_kbps=192,
        input_channels=2,
        target_format="ogg",
        target_bitrate_kbps=128,
        target_channels=1,
    )


# ==============================================================================
# TESTS: ConvertAudioUseCase
# ==============================================================================

class TestConvertAudioUseCase:
    """Тестирование сценария конвертации аудио."""

    @patch("pathlib.Path.is_file", return_value=True)
    @patch("pathlib.Path.exists", return_value=True)  # Мок проверки файла
    def test_execute_success_flow(self, mock_repository, mock_converter, sample_record_data):
        """
        Сценарий: Успешная конвертация.
        Проверяем:
        1. Repository запрашивается по ID.
        2. Конвертер вызывается с корректными Domain-параметрами.
        3. Repository обновляет статус на SUCCESS.
        4. Use Case возвращает успешный Response.
        """
        # 1. Настраиваем поведение моков (Arrange)
        mock_repository.get_by_id.return_value = sample_record_data

        expected_output_path = Path("data/output/test_audio_converted.ogg")
        mock_converter.convert.return_value = ConversionResult(
            output_path=expected_output_path,
            input_spec=MagicMock(),  # Детали spec не важны для этого теста
            output_spec=MagicMock(),
            success=True,
            error_message=None,
        )

        # 2. Инициализируем Use Case (Act)
        use_case = ConvertAudioUseCase(converter=mock_converter, repository=mock_repository)
        request = ConvertAudioRequest(record_id=1)
        response = use_case.execute(request)

        # 3. Проверяем результаты (Assert)
        assert response.success is True
        assert response.output_filename == "test_audio_converted.ogg"
        assert response.error_message is None

        # Проверяем, что конвертер был вызван с правильными Domain-объектами
        mock_converter.convert.assert_called_once()
        call_args = mock_converter.convert.call_args[0][0]  # Получаем первый аргумент вызова
        assert isinstance(call_args, ConversionParams)
        assert call_args.target_format == AudioFormat.OGG
        assert call_args.target_bitrate == Bitrate(128)
        assert call_args.target_channels == Channels(1)

        # Проверяем, что репозиторий зафиксировал успех
        mock_repository.mark_success.assert_called_once_with(1, "test_audio_converted.ogg")
        mock_repository.mark_failed.assert_not_called()

    @patch("pathlib.Path.is_file", return_value=True)
    @patch("pathlib.Path.exists", return_value=True)  # ← Мокируем проверку файла
    def test_execute_converter_failure(self, mock_repository, mock_converter, sample_record_data):
        """
        Сценарий: Конвертер вернул ошибку (например, повреждённый файл).
        Проверяем: Статус меняется на FAILED, ошибка сохраняется.
        """
        mock_repository.get_by_id.return_value = sample_record_data
        mock_converter.convert.return_value = ConversionResult(
            output_path=Path("data/output/test_audio_converted.ogg"),
            input_spec=MagicMock(),
            output_spec=MagicMock(),
            success=False,
            error_message="Invalid audio stream",
        )

        use_case = ConvertAudioUseCase(converter=mock_converter, repository=mock_repository)
        response = use_case.execute(ConvertAudioRequest(record_id=1))

        assert response.success is False
        assert response.error_message == "Invalid audio stream"

        mock_repository.mark_failed.assert_called_once_with(1, "Invalid audio stream")
        mock_repository.mark_success.assert_not_called()

    def test_execute_record_not_found(self, mock_repository, mock_converter):
        """
        Сценарий: Запись с таким ID не найдена в БД.
        Проверяем: Use Case корректно обрабатывает исключение и не падает.
        """
        # Имитируем поведение Django: record.DoesNotExist
        mock_repository.get_by_id.side_effect = Exception("Record does not exist")

        use_case = ConvertAudioUseCase(converter=mock_converter, repository=mock_repository)
        response = use_case.execute(ConvertAudioRequest(record_id=999))

        assert response.success is False
        assert "Record not found" in response.error_message

        # Конвертер и обновление статуса не должны вызываться
        mock_converter.convert.assert_not_called()
        mock_repository.mark_success.assert_not_called()
        mock_repository.mark_failed.assert_not_called()


# ==============================================================================
# TESTS: GetStatisticsUseCase
# ==============================================================================

class TestGetStatisticsUseCase:
    """Тестирование сценария получения статистики."""

    def test_execute_returns_statistics(self, mock_repository):
        """
        Сценарий: Запрос статистики.
        Проверяем: Use Case просто делегирует вызов и оборачивает результат.
        """
        expected_stats = {"PENDING": 2, "SUCCESS": 5, "FAILED": 1, "total": 8}
        mock_repository.get_statistics.return_value = expected_stats

        use_case = GetStatisticsUseCase(repository=mock_repository)
        response = use_case.execute()

        assert isinstance(response, StatisticsResponse)
        assert response.statistics == expected_stats
        mock_repository.get_statistics.assert_called_once()