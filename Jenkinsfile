pipeline {
    // Агент — любой доступный узел Jenkins
    agent any

    // Переменные окружения пайплайна
    environment {
        // Имя Docker-образа
        DOCKER_IMAGE = 'converter-clean'
        // Тег = номер сборки Jenkins (уникальный для каждого запуска)
        DOCKER_TAG   = "${env.BUILD_NUMBER}"
        // Полный образ с тегом
        FULL_IMAGE   = "${DOCKER_IMAGE}:${DOCKER_TAG}"
    }

    stages {
        //  Этап 1: Сборка Docker-образа
        stage('Build Docker Image') {
            steps {
                echo " Сборка Docker-образа: ${FULL_IMAGE}"
                // bat — потому что Jenkins запущен на Windows
                // -f Dockerfile — явно указываем файл, если их несколько
                // -t — тег образа
                // . — контекст сборки (текущая директория workspace)
                bat "docker build -f Dockerfile -t ${FULL_IMAGE} ."
                   }
        }

        //  Этап 2: Запуск тестов внутри контейнера
        stage('Run Tests') {
            steps {
                echo "Запуск тестов в контейнере..."
                // docker run:
                //   --rm          — удалить контейнер после завершения (не засорять систему)
                //   -v ...        — пробросить workspace в контейнер (опционально, но полезно для отладки)
                //   -e ...        — передать переменные окружения Django
                //   --entrypoint  — переопределить CMD из Dockerfile (запустить pytest вместо сервера)
                bat """
                    docker run --rm ^
                        -e DJANGO_SETTINGS_MODULE=config.settings ^
                        -e PYTHONUNBUFFERED=1 ^
                        --entrypoint pytest ^
                        ${FULL_IMAGE} ^
                        tests/ -v --tb=short --no-header
                """
            }
        }

        // ===== Этап 3: Очистка docker образа =====
        stage('Cleanup') {
            steps {
                echo "Очистка Docker-образа после сборки..."
                // Удаляем образ, чтобы не забивать диск на каждой сборке
                // || true — чтобы этап не падал, если образа нет
                bat "docker rmi ${FULL_IMAGE} || exit 0"
            }
        }
    }

    // ===== Пост-действия: уведомления о результате =====
    post {
        success {
            echo "Пайплайн завершён успешно: все тесты прошли."
        }
        failure {
            echo "Пайплайн упал. Проверь Console Output для деталей."
        }
        always {
            // Всегда показываем список Docker-образов (для отладки)
            bat "docker images ${DOCKER_IMAGE} || exit 0"
        }
    }
}