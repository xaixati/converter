from rest_framework import serializers
from .models import ConversionRecord, ConversionStatus


class ConversionRecordSerializer(serializers.ModelSerializer):
    """
    Сериализатор защищает модель от невалидных данных извне.
    """

    status_display = serializers.CharField(
        source='get_status_display',
        read_only=True
    )

    class Meta:
        model = ConversionRecord
        fields = [
            # Идентификатор (read-only)
            'id',

            # Входные данные (клиент может передавать)
            'input_filename',
            'input_format',
            'input_bitrate_kbps',
            'input_channels',

            # Целевые параметры (клиент может передавать)
            'target_format',
            'target_bitrate_kbps',
            'target_channels',

            # Результат read-only
            'status',
            'status_display',
            'output_filename',
            'error_message',

            # Временные метки read-only, автоматические
            'created_at',
            'updated_at',
        ]

        # Поля, которые клиент НЕ может передавать при создании/обновлении
        read_only_fields = [
            'id',  # Генерируется БД
            'status',  #
            'output_filename',
            'error_message',
            'created_at',
            'updated_at',
        ]

    # валидация

    def validate_input_format(self, value: str) -> str:
        valid_formats = ['mp3', 'ogg']
        if value.lower() not in valid_formats:
            raise serializers.ValidationError(
                f"Недопустимый формат: {value}. Допустимые: {', '.join(valid_formats)}"
            )
        return value.lower()

    def validate_target_format(self, value: str) -> str:
        return self.validate_input_format(value)

