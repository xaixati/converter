from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.request import Request
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from django_filters.rest_framework import DjangoFilterBackend
from django.db import models

from .models import ConversionRecord, ConversionStatus
from .serializers import ConversionRecordSerializer


# Application Layer (Use Cases + DTO)
from src.application.use_cases import ConvertAudioUseCase, GetStatisticsUseCase
from src.application.dto import ConvertAudioRequest

# Infrastructure Layer
from src.infrastructure.ffmpeg_converter import FFmpegConverter
from src.infrastructure.repositories import DjangoConversionRepository

class ConversionRecordViewSet(viewsets.ModelViewSet):
    """
    ViewSet для CRUD операций с задачами конвертации.

    ModelViewSet это базовый класс в котором уже есть все crud операции.
    Обычным наследованием встраиваем их, что-бы вручную не пропмсывать.
    """

    # ========== Базовая конфигурация ==========

    # QuerySet — это "ленивый" SQL-запрос
    queryset = ConversionRecord.objects.all()

    # Model ↔ JSON
    serializer_class = ConversionRecordSerializer

    permission_classes = [IsAuthenticated]

    filter_backends = [
        DjangoFilterBackend,  # Фильтрация по точным значениям (?status=PENDING)
        filters.SearchFilter,  # Поиск по тексту (?search=song.mp3)
        filters.OrderingFilter,  # Сортировка (?ordering=-created_at)
    ]


    filterset_fields = {
        'status': ['exact'],  # ?status=PENDING
        'input_format': ['exact'],  # ?input_format=mp3
        'target_format': ['exact'],  # ?target_format=ogg
        'input_channels': ['exact'],  # ?input_channels=2
        'target_channels': ['exact'],  # ?target_channels=1
    }


    search_fields = [
        'input_filename',
        'output_filename',
    ]


    ordering_fields = [
        'created_at',
        'updated_at',
        'input_bitrate_kbps',
        'target_bitrate_kbps',
    ]

    # Сортировка по умолчанию, новые записи сверху
    ordering = ['-created_at']

    def perform_create(self, serializer):
        """
        Создание записи + запуск конвертации.

        """
        # Сохраняем запись (Presentation Layer)
        record = serializer.save()

        # Dependency Injection: создаём конкретные реализации
        converter = FFmpegConverter()
        repository = DjangoConversionRepository()

        # Создаём Use Case и внедряем зависимости
        use_case = ConvertAudioUseCase(
            converter=converter,
            repository=repository,
        )

        # View не нужно делать ничего вся логика в Use Case.
        use_case.execute(ConvertAudioRequest(record_id=record.id))

    def get_permissions(self):
        """Удаление записей доступно только администраторам."""
        if self.action == 'destroy':
            return [IsAuthenticated(), IsAdminUser()]
        return [IsAuthenticated()]

    @action(detail=False, methods=['get'], url_path='stats')
    def get_statistics(self, request: Request) -> Response:
        """
        Получить статистику по задачам конвертации.

        HTTP: GET /api/conversions/stats/

        View -> GetStatisticsUseCase - Repository -> БД
        View не знает про ORM, только про Use Case.
        """
        repository = DjangoConversionRepository()

        use_case = GetStatisticsUseCase(repository=repository)

        response = use_case.execute()

        return Response(response.statistics, status=status.HTTP_200_OK)