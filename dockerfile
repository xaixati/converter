# python:3.11-slim — минимальный Debian + Python 3.11 (~120 МБ) Slim ускоряет сборку
FROM python:3.11-slim

LABEL maintainer="xaixati"
LABEL description="Audio converter Django app with CI/CD"

# Переменные окружения
# PYTHONDONTWRITEBYTECODE=1 — не создавать .pyc мусор (pyth-compiled-files)
# PYTHONUNBUFFERED=1 — вывод в консоль без буферизации - для логов
# PIP_NO_CACHE_DIR=1 — не кэшировать wheel-файлы - экономия места в образе
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# --no-install-recommends для экономии места, по идее рекомендации и не нужны нам
# rm -rf /var/lib/apt/lists/* — очистка кэша apt после установки
# ===== ВРЕМЕННО ОТКЛЮЧЕНО ДЛЯ ТЕСТА =====
# RUN apt-get update && \
#     apt-get install -y --no-install-recommends ffmpeg && \
#     apt-get clean && \
#     rm -rf /var/lib/apt/lists/*

# Все относительные пути в контейнере будут от /app
WORKDIR /app

# Копирование зависимостей
# Docker будет переустанавливать pip-пакеты только если изменится requirements.txt
COPY requirements.txt .

# -r будет именно зависимости устанавливать, а не requirements как пакет пытаться установить
RUN pip install --upgrade pip && \
    pip install -r requirements.txt

# Копируем исходный код после установки зависимостей, больше кэширование
COPY . .

# -p нужен если создаются папки вида родитель/потомок
RUN mkdir -p data/input data/output

# Открытие порта
# Django по умолчанию на 8000. EXPOSE — это документация, не реальное открытие.
EXPOSE 8000

# ===== Точка входа =====
# По умолчанию запускаем Django-сервер, можно использовать ENTRYPOINT, но для CI/CD нужна будет cmd
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]