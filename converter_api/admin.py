from django.contrib import admin

from .models import ConversionRecord, ConversionStatus


@admin.register(ConversionRecord)
class ConversionRecordAdmin(admin.ModelAdmin):
    """
    Настройка отображения модели ConversionRecord в админ-панели Django.

    """

    # Поля, которые будут отображаться в виде таблицы
    list_display = (
        'id',
        'input_filename',
        'input_format',
        'target_format',
        'status',
        'created_at'
    )

    list_filter = (
        'status',
        'input_format',
        'target_format',
        'created_at'
    )

    search_fields = (
        'input_filename',
        'output_filename',
        'error_message'
    )

    readonly_fields = (
        'id',
        'status',
        'output_filename',
        'error_message',
        'created_at',
        'updated_at'
    )

    ordering = ('-created_at',)