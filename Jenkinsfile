pipeline {
    agent any

    environment {
        IMAGE_SECURE = "docker-security-audit:jenkins-secure"
        IMAGE_VULN   = "docker-security-audit:jenkins-vulnerable"
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Lint & Unit Tests') {
            steps {
                sh '''
                    python3 -m venv .venv
                    . .venv/bin/activate
                    pip install -r requirements-dev.txt
                    ruff check app tests load_tests
                    pytest -v
                '''
            }
        }

        stage('Docker Build (Vulnerable vs Secure)') {
            steps {
                sh """
                    docker build -f Dockerfile.vulnerable -t ${IMAGE_VULN} .
                    docker build -f Dockerfile.secure -t ${IMAGE_SECURE} .
                """
            }
        }

        stage('Security Scan (Trivy)') {
            steps {
                sh """
                    docker run --rm -v /var/run/docker.sock:/var/run/docker.sock \
                        aquasec/trivy:latest image --severity HIGH,CRITICAL ${IMAGE_VULN} || true
                    docker run --rm -v /var/run/docker.sock:/var/run/docker.sock \
                        aquasec/trivy:latest image --exit-code 1 --ignore-unfixed --severity CRITICAL ${IMAGE_SECURE}
                """
            }
        }
    }

    post {
        always {
            sh "docker rmi ${IMAGE_VULN} ${IMAGE_SECURE} || true"
        }
    }
}
