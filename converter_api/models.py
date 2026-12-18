from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError


class ConversionStatus(models.TextChoices):
    # тут важно уточнить, только классы наследуемые от models.Model попадут в бд при миграции.
    # default=ConversionStatus.PENDING, в бд будет просто лежать это поле с типом varchar
    PENDING = 'PENDING', 'Ожидает обработки'
    PROCESSING = 'PROCESSING', 'В процессе конвертации'
    SUCCESS = 'SUCCESS', 'Успешно завершено'
    FAILED = 'FAILED', 'Ошибка конвертации'


class ConversionRecord(models.Model):

    objects = models.Manager() # pycharm жалуется без явного объявления

    # ========== Метаданные входного файла ==========
    input_filename = models.CharField(
        max_length=255,
        verbose_name="Имя входного файла"
    )

    input_format = models.CharField(
        max_length=3,
        choices=[('mp3', 'MP3'), ('ogg', 'OGG')],
        verbose_name="Входной формат"
    )

    input_bitrate_kbps = models.IntegerField(
        validators=[MinValueValidator(32, "Битрейт не может быть меньше 32 kbps")],
        verbose_name="Битрейт входа (kbps)"
    )

    input_channels = models.IntegerField(
        validators=[
            MinValueValidator(1, "Минимум 1 канал (MONO)"),
            MaxValueValidator(2, "Максимум 2 канала (STEREO)")
        ],
        verbose_name="Каналы входа"
    )

    # ========== Целевые параметры конвертации ==========
    target_format = models.CharField(
        max_length=3,
        choices=[('mp3', 'MP3'), ('ogg', 'OGG')],
        verbose_name="Целевой формат"
    )

    target_bitrate_kbps = models.IntegerField(
        validators=[MinValueValidator(32, "Минимальный битрейт: 32 kbps")],
        verbose_name="Целевой битрейт (kbps)"
    )

    target_channels = models.IntegerField(
        validators=[
            MinValueValidator(1, "Минимум 1 канал (MONO)"),
            MaxValueValidator(2, "Максимум 2 канала (STEREO)")
        ],
        verbose_name="Целевые каналы"
    )

    # ========== Результат конвертации ==========
    status = models.CharField(
        max_length=20,
        choices=ConversionStatus.choices,
        default=ConversionStatus.PENDING,
        verbose_name="Статус",
    )

    output_filename = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Имя выходного файла"
    )

    error_message = models.TextField(
        blank=True,
        null=True,
        verbose_name="Ошибка"
    )

    # ========== Временные метки ==========
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Задача конвертации'
        verbose_name_plural = 'Задачи конвертации'

    def __str__(self) -> str:
        return f"[{self.status}] {self.input_filename} → {self.target_format}"