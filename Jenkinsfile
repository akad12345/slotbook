pipeline {
    agent any

    options {
        timeout(time: 20, unit: 'MINUTES')
    }

    environment {
        PATH = "C:\\Users\\victo\\AppData\\Local\\Programs\\Python\\Python312;C:\\Users\\victo\\AppData\\Local\\Programs\\DockerDesktop\\resources\\bin;${env.PATH}"
        DOCKER_HOST = 'npipe:////./pipe/dockerDesktopLinuxEngine'
        PYTHONDONTWRITEBYTECODE = '1'
        VERSION = '1.0.0'
    }

    stages {
        stage('Install dependencies') {
            steps {
                bat '''
                    if not exist .venv python -m venv .venv
                    .venv\\Scripts\\python -m pip install -r requirements.txt
                '''
            }
        }

        stage('Lint') {
            steps {
                bat '.venv\\Scripts\\flake8 src tests --max-line-length=100'
            }
        }

        stage('Unit tests') {
            steps {
                bat '.venv\\Scripts\\pytest -m "not integration and not regression" --junitxml=unit.xml --cov=src --cov-report=xml --cov-report=term --cov-fail-under=80'
            }
        }

        stage('Integration and regression tests') {
            steps {
                bat '.venv\\Scripts\\pytest -m "integration or regression" --junitxml=integration-regression.xml'
            }
        }

        stage('Security scan') {
            steps {
                bat '.venv\\Scripts\\bandit -r src -ll -f txt -o bandit-report.txt'
            }
        }

        stage('Package release') {
            steps {
                bat '''
                    powershell -NoProfile -Command "New-Item -ItemType Directory -Force dist | Out-Null; Compress-Archive -Path src,requirements.txt,README.md -DestinationPath dist\\slotbook-%VERSION%-build%BUILD_NUMBER%.zip -Force"
                '''
            }
        }

        stage('Docker build') {
            steps {
                bat 'docker build --target runtime -t slotbook:%VERSION% .'
            }
        }

        stage('Smoke test') {
            steps {
                bat '''
                    docker run --rm slotbook:%VERSION% > smoke.log 2>&1
                    findstr /C:"SlotBook sample data" smoke.log
                    findstr /C:"FAIL Grace" smoke.log
                '''
            }
        }
    }

    post {
        always {
            junit allowEmptyResults: true, testResults: 'unit.xml, integration-regression.xml'
            archiveArtifacts artifacts: 'dist/*.zip, bandit-report.txt, coverage.xml, smoke.log', allowEmptyArchive: true
        }
    }
}