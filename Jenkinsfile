pipeline {
    agent any

    stages {
        stage('Check tools') {
            steps {
                bat '''
                    @echo off
                    whoami
                    where git
                    where python
                    where docker
                    exit /b 0
                '''
            }
        }
    }
}