"""
Интеграционные тесты для Infrastructure Layer (DjangoConversionRepository).

проверить корректности маппинга между Django ORM и Application DTO.
pytest-django + реальная тестовая БД SQLite

"""
import pytest
from django.core.exceptions import ObjectDoesNotExist

from converter_api.models import ConversionRecord, ConversionStatus
from src.application.dto import ConversionRecordData
from src.infrastructure.repositories import DjangoConversionRepository

@pytest.fixture
def repository() -> DjangoConversionRepository:
    """Создаёт экземпляр Repository."""
    return DjangoConversionRepository()


@pytest.fixture
def sample_record(db) -> ConversionRecord:
    """
    Создаёт тестовую запись в БД

    Параметр `db` — это fixture из pytest-django, который автоматически создаёт тестовую БД для теста
    """
    return ConversionRecord.objects.create(
        input_filename="test_audio.mp3",
        input_format="mp3",
        input_bitrate_kbps=192,
        input_channels=2,
        target_format="ogg",
        target_bitrate_kbps=128,
        target_channels=1,
        status=ConversionStatus.PENDING,
    )


@pytest.mark.django_db
class TestGetById:

    def test_get_by_id_returns_correct_data(self, repository, sample_record):
        """
        Запрос существующей записи
        Проверяем конкретный маппинг всех полей из Django Model в Application DTO
        """
        record_data = repository.get_by_id(sample_record.id)

        assert isinstance(record_data, ConversionRecordData)

        assert record_data.id == sample_record.id
        assert record_data.input_filename == "test_audio.mp3"
        assert record_data.input_format == "mp3"
        assert record_data.input_bitrate_kbps == 192
        assert record_data.input_channels == 2
        assert record_data.target_format == "ogg"
        assert record_data.target_bitrate_kbps == 128
        assert record_data.target_channels == 1

    def test_get_by_id_raises_exception_for_nonexistent(self, repository):
        """
        Запрос несуществующей записи
        """
        with pytest.raises(ObjectDoesNotExist):
            repository.get_by_id(99999)



@pytest.mark.django_db
class TestMarkSuccess:

    def test_mark_success_updates_status_and_output(self, repository, sample_record):
        """
        Успешная конвертация
        Статус меняется на SUCCESS, output_filename сохраняется
        """
        repository.mark_success(sample_record.id, "test_audio_converted.ogg")

        # Перечитываем из БД
        sample_record.refresh_from_db()

        assert sample_record.status == ConversionStatus.SUCCESS
        assert sample_record.output_filename == "test_audio_converted.ogg"
        assert sample_record.error_message is None

    def test_mark_success_clears_error_message(self, repository, sample_record):
        """
        случай - повторная конвертация после ошибки
        Проверяем: error_message очищается при успешной конвертации
        """
        # Сначала помечаем как_failed
        sample_record.status = ConversionStatus.FAILED
        sample_record.error_message = "Previous error"
        sample_record.save()

        # Теперь помечаем как success
        repository.mark_success(sample_record.id, "output.ogg")

        sample_record.refresh_from_db()
        assert sample_record.status == ConversionStatus.SUCCESS
        assert sample_record.error_message is None


@pytest.mark.django_db
class TestMarkFailed:

    def test_mark_failed_updates_status_and_error(self, repository, sample_record):
        """
        случай неудачнай конвертации.
        статус должен поменятся на FAILED, error_message сохраняется.
        """
        repository.mark_failed(sample_record.id, "FFmpeg failed: invalid audio stream")

        sample_record.refresh_from_db()

        assert sample_record.status == ConversionStatus.FAILED
        assert sample_record.error_message == "FFmpeg failed: invalid audio stream"



@pytest.mark.django_db
class TestGetStatistics:

    def test_get_statistics_empty_database(self, repository):
        """
        БД пуста - статистика возвращает только total=0
        """
        stats = repository.get_statistics()

        assert stats["total"] == 0
        # Другие статусы отсутствуют (словарь пуст, кроме total)
        assert len(stats) == 1

    def test_get_statistics_with_records(self, repository):
        """
        В БД есть записи с разными статусами - статистика корректно группирует и подсчитывает
        """
        # Создаём записи с разными статусами
        ConversionRecord.objects.create(
            input_filename="file1.mp3",
            input_format="mp3",
            input_bitrate_kbps=128,
            input_channels=2,
            target_format="ogg",
            target_bitrate_kbps=96,
            target_channels=1,
            status=ConversionStatus.PENDING,
        )
        ConversionRecord.objects.create(
            input_filename="file2.mp3",
            input_format="mp3",
            input_bitrate_kbps=128,
            input_channels=2,
            target_format="ogg",
            target_bitrate_kbps=96,
            target_channels=1,
            status=ConversionStatus.PENDING,
        )
        ConversionRecord.objects.create(
            input_filename="file3.mp3",
            input_format="mp3",
            input_bitrate_kbps=128,
            input_channels=2,
            target_format="ogg",
            target_bitrate_kbps=96,
            target_channels=1,
            status=ConversionStatus.SUCCESS,
        )
        ConversionRecord.objects.create(
            input_filename="file4.mp3",
            input_format="mp3",
            input_bitrate_kbps=128,
            input_channels=2,
            target_format="ogg",
            target_bitrate_kbps=96,
            target_channels=1,
            status=ConversionStatus.FAILED,
        )

        stats = repository.get_statistics()

        assert stats["PENDING"] == 2
        assert stats["SUCCESS"] == 1
        assert stats["FAILED"] == 1
        assert stats["total"] == 4

    def test_get_statistics_includes_total(self, repository):
        """
        Проверка, что total = сумма всех статусов.
        """
        ConversionRecord.objects.create(
            input_filename="file1.mp3",
            input_format="mp3",
            input_bitrate_kbps=128,
            input_channels=2,
            target_format="ogg",
            target_bitrate_kbps=96,
            target_channels=1,
            status=ConversionStatus.SUCCESS,
        )
        ConversionRecord.objects.create(
            input_filename="file2.mp3",
            input_format="mp3",
            input_bitrate_kbps=128,
            input_channels=2,
            target_format="ogg",
            target_bitrate_kbps=96,
            target_channels=1,
            status=ConversionStatus.SUCCESS,
        )

        stats = repository.get_statistics()

        # total должен быть равен сумме всех статусов
        assert stats["total"] == stats["SUCCESS"]