pipeline {
    agent any

        environment {
        PATH = "C:\\Users\\victo\\AppData\\Local\\Programs\\Python\\Python312;C:\\Users\\victo\\AppData\\Local\\Programs\\DockerDesktop\\resources\\bin;${env.PATH}"
        DOCKER_HOST = 'npipe:////./pipe/dockerDesktopLinuxEngine'
    }

    stages {
        stage('Check tools') {
            steps {
                bat '''
                    @echo off
                    whoami
                    python --version
                    docker --version
                    docker version
                    exit /b 0
                '''
            }
        }
    }
}