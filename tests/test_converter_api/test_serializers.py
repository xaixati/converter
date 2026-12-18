"""
Unit tests for ConversionRecordSerializer.

Coverage goals:
- Serialization (Model → JSON)
- Deserialization (JSON → Model)
- Validation of input data
- Read-only fields protection
"""
from django.test import TestCase
from rest_framework.exceptions import ValidationError
from converter_api.models import ConversionRecord, ConversionStatus
from converter_api.serializers import ConversionRecordSerializer


class ConversionRecordSerializerTest(TestCase):
    """Тестирование сериализатора."""

    def setUp(self):
        self.valid_data = {
            "input_filename": "song.mp3",
            "input_format": "mp3",
            "input_bitrate_kbps": 192,
            "input_channels": 2,
            "target_format": "ogg",
            "target_bitrate_kbps": 128,
            "target_channels": 2,
        }

    def test_serialization(self):
        """Проверка: модель корректно преобразуется в JSON."""
        record = ConversionRecord.objects.create(**self.valid_data)
        serializer = ConversionRecordSerializer(record)
        data = serializer.data

        self.assertEqual(data["input_filename"], "song.mp3")
        self.assertEqual(data["status"], ConversionStatus.PENDING)
        self.assertIn("status_display", data)  # Вычисляемое поле
        self.assertIn("created_at", data)

    def test_deserialization_valid(self):
        """Проверка: валидный JSON успешно создаёт объект."""
        serializer = ConversionRecordSerializer(data=self.valid_data)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        record = serializer.save()
        self.assertEqual(record.input_filename, "song.mp3")
        self.assertEqual(record.status, ConversionStatus.PENDING)

    def test_deserialization_invalid_format(self):
        """Проверка: недопустимый формат отклоняется."""
        invalid_data = self.valid_data.copy()
        invalid_data["input_format"] = "wav"
        serializer = ConversionRecordSerializer(data=invalid_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("input_format", serializer.errors)

    def test_deserialization_invalid_bitrate(self):
        """Проверка: битрейт < 32 отклоняется."""
        invalid_data = self.valid_data.copy()
        invalid_data["input_bitrate_kbps"] = 16
        serializer = ConversionRecordSerializer(data=invalid_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("input_bitrate_kbps", serializer.errors)

    def test_read_only_fields_ignored(self):
        """Проверка: read-only поля (id, status) игнорируются при создании."""
        data_with_readonly = self.valid_data.copy()
        data_with_readonly["id"] = 999
        data_with_readonly["status"] = ConversionStatus.SUCCESS  # Клиент не должен это задавать

        serializer = ConversionRecordSerializer(data=data_with_readonly)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        record = serializer.save()

        # ID сгенерирован БД, а не взят из данных
        self.assertNotEqual(record.id, 999)
        # Статус — дефолтный PENDING, а не SUCCESS из данных
        self.assertEqual(record.status, ConversionStatus.PENDING)