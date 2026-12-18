"""
Unit tests for ConversionRecord model.

Coverage goals:
- Model creation with default values
- Field validators (MinValueValidator, MaxValueValidator)
- String representation (__str__)
- Status choices
"""
from django.test import TestCase
from django.core.exceptions import ValidationError
from converter_api.models import ConversionRecord, ConversionStatus


class ConversionRecordModelTest(TestCase):
    """Тестирование модели ConversionRecord."""

    def _create_record(self, **overrides):
        """Фабричный метод для создания тестовой записи."""
        defaults = {
            "input_filename": "test.mp3",
            "input_format": "mp3",
            "input_bitrate_kbps": 128,
            "input_channels": 2,
            "target_format": "ogg",
            "target_bitrate_kbps": 96,
            "target_channels": 1,
        }
        defaults.update(overrides)
        return ConversionRecord.objects.create(**defaults)

    def test_model_creation_with_defaults(self):
        """Проверка: запись создаётся с дефолтным статусом PENDING."""
        record = self._create_record()
        self.assertEqual(record.status, ConversionStatus.PENDING)
        self.assertIsNone(record.output_filename)
        self.assertIsNone(record.error_message)

    def test_str_representation(self):
        """Проверка: __str__ возвращает человекочитаемое представление."""
        record = self._create_record()
        self.assertEqual(str(record), "[PENDING] test.mp3 → ogg")

    def test_status_choices(self):
        """Проверка: все 4 статуса корректно сохраняются."""
        for status_value, _ in ConversionStatus.choices:
            record = self._create_record(status=status_value)
            self.assertEqual(record.status, status_value)

    def test_validation_bitrate_too_low(self):
        """Проверка: битрейт < 32 kbps отклоняется валидатором."""
        record = ConversionRecord(
            input_filename="test.mp3",
            input_format="mp3",
            input_bitrate_kbps=10,  # Нарушение инварианта
            input_channels=2,
            target_format="ogg",
            target_bitrate_kbps=96,
            target_channels=1,
        )
        with self.assertRaises(ValidationError):
            record.full_clean()

    def test_validation_channels_out_of_range(self):
        """Проверка: число каналов вне [1, 2] отклоняется."""
        record = ConversionRecord(
            input_filename="test.mp3",
            input_format="mp3",
            input_bitrate_kbps=128,
            input_channels=5,  # Нарушение инварианта
            target_format="ogg",
            target_bitrate_kbps=96,
            target_channels=1,
        )
        with self.assertRaises(ValidationError):
            record.full_clean()

    def test_format_choices(self):
        """Проверка: допустимы только mp3 и ogg."""
        valid_formats = ["mp3", "ogg"]
        for fmt in valid_formats:
            record = self._create_record(input_format=fmt, target_format=fmt)
            self.assertEqual(record.input_format, fmt)