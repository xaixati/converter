pipeline {
    agent any

    environment {
        DOCKER_IMAGE = 'converter'
        DOCKER_TAG   = 'dev'
        FULL_IMAGE   = "${DOCKER_IMAGE}:${DOCKER_TAG}"
    }

    stages {
        stage('Run Tests') {
            steps {
                echo "Запуск тестов в контейнере: ${FULL_IMAGE}"
                powershell """
                    docker run --rm `
                        -e DJANGO_SETTINGS_MODULE=config.settings `
                        -e PYTHONUNBUFFERED=1 `
                        --entrypoint pytest `
                        ${env.FULL_IMAGE} `
                        tests/ -v --tb=short --no-header
                """
            }
        }
    }

    post {
        success {
            echo "CI/CD pipeline success: all tests passed in container."
        }
        failure {
            echo "Pipeline failed. Check Console Output."
        }
    }
}