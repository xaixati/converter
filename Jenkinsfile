pipeline {
    agent any

    environment {
        DOCKER_IMAGE = 'converter-test'
        DOCKER_TAG   = "${env.BUILD_NUMBER}"
        FULL_IMAGE   = "${DOCKER_IMAGE}:${DOCKER_TAG}"
    }

    stages {
        stage('Build Docker Image') {
            steps {
                echo "Сборка образа: ${FULL_IMAGE}"
                        bat "docker build --progress=plain -f Dockerfile -t ${FULL_IMAGE} ."
            }
        }

        stage('Run Tests') {
            steps {
                echo "Запуск тестов..."
                bat "docker run --rm -e DJANGO_SETTINGS_MODULE=config.settings --entrypoint pytest ${FULL_IMAGE} tests/ -v --tb=short"
            }
        }

        stage('Cleanup') {
            steps {
                echo "Очистка..."
                bat "docker rmi ${FULL_IMAGE} || exit 0"
            }
        }
    }

    post {
        success {
            echo "Успех!"
        }
        failure {
            echo "Ошибка!"
        }
    }
}