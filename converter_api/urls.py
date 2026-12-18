from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ConversionRecordViewSet



# DefaultRouter автоматически генерирует URL'ы для ViewSet
router = DefaultRouter()

# Регистрируем ViewSet с префиксом 'conversions' все URL'ы будут начинаться с /conversions/
router.register(r'conversions', ConversionRecordViewSet, basename='conversion')



urlpatterns = [
    # include(router.urls) связывает все URL'ы, сгенерированные роутером с представлениями. Методы id и create вшиты в него.
    # Ниже примеры. Если собственные методы в views заданы, он и их подтянет.
    # path('conversions/', ConversionRecordViewSet.as_view({'get': 'list', 'post': 'create'})),
    # path('conversions/{id}/', ConversionRecordViewSet.as_view({'get': 'retrieve', ...})),
    # path('conversions/stats/', ConversionRecordViewSet.as_view({'get': 'get_statistics'})),
    path('', include(router.urls)),
]