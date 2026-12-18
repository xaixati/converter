"""
Unit tests for ConversionRecordViewSet (API endpoints).

Coverage goals:
- CRUD operations (list, create, retrieve, update, destroy)
- Authentication (unauthorized → 401)
- Permissions (non-admin cannot delete → 403)
- Filtering, search, ordering
- Custom endpoint (stats)
- Pagination
"""
from django.test import TestCase
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework import status
from rest_framework.authtoken.models import Token
from converter_api.models import ConversionRecord, ConversionStatus


class ConversionRecordAPITest(TestCase):
    """Тестирование REST API endpoints."""

    def setUp(self):
        self.client = APIClient()

        # Создаём пользователей
        self.user = User.objects.create_user(username="testuser", password="pass123")
        self.admin = User.objects.create_user(
            username="admin", password="pass123",
            is_staff=True, is_superuser=True
        )

        # Создаём токены
        self.user_token = Token.objects.create(user=self.user)
        self.admin_token = Token.objects.create(user=self.admin)

        self.url = "/api/conversions/"

    def _create_record(self, **overrides):
        """Фабрика тестовых записей."""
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

    def _auth_as(self, token):
        """Установить токен авторизации."""
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")

    # ===== Аутентификация =====

    def test_unauthorized_access(self):
        """Без токена — 401."""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_authorized_access(self):
        """С токеном — 200."""
        self._auth_as(self.user_token)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    # ===== CRUD =====

    def test_create_record(self):
        """POST создаёт новую запись."""
        self._auth_as(self.user_token)
        data = {
            "input_filename": "new.mp3",
            "input_format": "mp3",
            "input_bitrate_kbps": 192,
            "input_channels": 2,
            "target_format": "ogg",
            "target_bitrate_kbps": 128,
            "target_channels": 2,
        }
        response = self.client.post(self.url, data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(ConversionRecord.objects.count(), 1)

    def test_retrieve_record(self):
        """GET /{id}/ возвращает одну запись."""
        self._auth_as(self.user_token)
        record = self._create_record()
        response = self.client.get(f"{self.url}{record.id}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["id"], record.id)

    def test_update_record(self):
        """PATCH обновляет запись."""
        self._auth_as(self.user_token)
        record = self._create_record()
        response = self.client.patch(
            f"{self.url}{record.id}/",
            {"input_bitrate_kbps": 256},
            format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        record.refresh_from_db()
        self.assertEqual(record.input_bitrate_kbps, 256)

    # ===== Права доступа =====

    def test_delete_forbidden_for_user(self):
        """Обычный пользователь не может удалять — 403."""
        self._auth_as(self.user_token)
        record = self._create_record()
        response = self.client.delete(f"{self.url}{record.id}/")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_delete_allowed_for_admin(self):
        """Админ может удалять — 204."""
        self._auth_as(self.admin_token)
        record = self._create_record()
        response = self.client.delete(f"{self.url}{record.id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(ConversionRecord.objects.count(), 0)

    # ===== Фильтрация и поиск =====

    def test_filter_by_status(self):
        """Фильтрация по статусу работает."""
        self._auth_as(self.user_token)
        self._create_record(status=ConversionStatus.PENDING)
        self._create_record(status=ConversionStatus.SUCCESS)

        response = self.client.get(f"{self.url}?status=PENDING")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)

    def test_search_by_filename(self):
        """Поиск по имени файла работает."""
        self._auth_as(self.user_token)
        self._create_record(input_filename="song.mp3")
        self._create_record(input_filename="track.mp3")

        response = self.client.get(f"{self.url}?search=song")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)

    # ===== Кастомный endpoint =====

    def test_stats_endpoint(self):
        """GET /stats/ возвращает статистику."""
        self._auth_as(self.user_token)
        self._create_record(status=ConversionStatus.PENDING)
        self._create_record(status=ConversionStatus.PENDING)
        self._create_record(status=ConversionStatus.SUCCESS)

        response = self.client.get(f"{self.url}stats/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["PENDING"], 2)
        self.assertEqual(response.data["SUCCESS"], 1)
        self.assertEqual(response.data["total"], 3)

    # ===== Пагинация =====

    def test_pagination(self):
        """Проверка, что ответ содержит поля пагинации."""
        self._auth_as(self.user_token)
        for i in range(15):  # PAGE_SIZE = 10
            self._create_record(input_filename=f"file{i}.mp3")

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("count", response.data)
        self.assertIn("next", response.data)
        self.assertIn("results", response.data)
        self.assertEqual(response.data["count"], 15)
        self.assertEqual(len(response.data["results"]), 10)  # Первая страница