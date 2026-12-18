"""
Infrastructure Layer - Repositories.

Реализация портов из Application Layer через конкретные технологии (Django ORM).
знает про: Django ORM (models, QuerySet), структуру БД, не знает про бизнес-логику (Use Cases)
"""
from django.db.models import Count

from converter_api.models import ConversionRecord, ConversionStatus
from src.application.dto import ConversionRecordData
from src.application.ports import ConversionRepository


class DjangoConversionRepository():
    """
    Реализация ConversionRepository через Django ORM.

    - ConversionRecord (Django Model) → ConversionRecordData (Application DTO)
    - Django QuerySet → dict (для статистики)
    """

    def get_by_id(self, record_id: int) -> ConversionRecordData:
        # Достаём Django Model из бд
        record: ConversionRecord = ConversionRecord.objects.get(id=record_id)

        # Django Model → Application DTO. Теперь класс не зависит от реализации django.models
        return ConversionRecordData(
            id=record.id, #обрати внимание, этого поля нет в django.models
            input_filename=record.input_filename,
            input_format=record.input_format,
            input_bitrate_kbps=record.input_bitrate_kbps,
            input_channels=record.input_channels,
            target_format=record.target_format,
            target_bitrate_kbps=record.target_bitrate_kbps,
            target_channels=record.target_channels,
        )

    def mark_success(self, record_id: int, output_filename: str) -> None:
        # Обновляем поля в БД
        ConversionRecord.objects.filter(id=record_id).update(
            status=ConversionStatus.SUCCESS,
            output_filename=output_filename,
            error_message=None,
        )

    def mark_failed(self, record_id: int, error_message: str) -> None:
        ConversionRecord.objects.filter(id=record_id).update(
            status=ConversionStatus.FAILED,
            error_message=error_message,
        )

    def get_statistics(self) -> dict[str, int]:

        # Группировка по статусу и подсчёт
        stats = (
            ConversionRecord.objects
                .values('status')
                .annotate(count=Count('id'))
                .order_by('status')
        )

        # QuerySet → dict
        result = {item['status']: item['count'] for item in stats}

        result['total'] = sum(result.values())

        return result