pipeline {
    agent any

    stages {
        stage('Test 1: Simple echo') {
            steps {
                echo 'Test 1: Simple echo'
                bat 'echo HELLO FROM JENKINS BAT'
            }
        }

        stage('Test 2: Docker version') {
            steps {
                echo 'Test 2: Docker version'
                bat 'docker --version'
            }
        }

        stage('Test 3: Docker ps') {
            steps {
                echo 'Test 3: Docker ps'
                bat 'docker ps'
            }
        }

        stage('Test 4: Docker image inspect') {
            steps {
                echo 'Test 4: Docker image inspect converter:dev'
                bat 'docker image inspect converter:dev'
            }
        }
    }

    post {
        success {
            echo 'All tests passed!'
        }
        failure {
            echo 'Some test failed. Check Console Output.'
        }
    }
}