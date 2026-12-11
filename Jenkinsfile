pipeline {
    agent none

    options {
        timestamps()
        buildDiscarder(logRotator(numToKeepStr: '10'))
    }

    stages {
        stage('Matrice Multi-Environnement (Python x Base OS)') {
            matrix {
                axes {
                    axis {
                        name 'PYTHON_VERSION'
                        values '3.11', '3.12'
                    }
                    axis {
                        name 'OS_VARIANT'
                        values 'slim', 'alpine'
                    }
                }

                // Exclusion d'une combinaison (equivalent de exclude dans GitHub Actions)
                excludes {
                    exclude {
                        axis { name 'PYTHON_VERSION'; values '3.11' }
                        axis { name 'OS_VARIANT';     values 'alpine' }
                    }
                }

                // Chaque cellule tourne dans son propre agent Docker isole
                agent {
                    docker {
                        image "python:${PYTHON_VERSION}-${OS_VARIANT}"
                        args '-u root'
                    }
                }

                stages {
                    stage('1. Dependances') {
                        steps {
                            sh 'python --version'
                            sh 'pip install --no-cache-dir -r requirements-ci.txt'
                        }
                    }
                    stage('2. Lint (Ruff)') {
                        steps {
                            sh 'python -m ruff check app tests scripts'
                        }
                    }
                    stage('3. Tests (Pytest + JUnit)') {
                        steps {
                            sh "mkdir -p reports && python -m pytest -v --junitxml=reports/junit-py${PYTHON_VERSION}-${OS_VARIANT}.xml"
                        }
                    }
                    stage('4. Build & Artefact') {
                        steps {
                            sh 'python scripts/build_artifact.py'
                        }
                    }
                }

                post {
                    always {
                        junit allowEmptyResults: true, testResults: 'reports/*.xml'
                        archiveArtifacts artifacts: 'dist/*', fingerprint: true, allowEmptyArchive: true
                    }
                }
            }
        }
    }

    post {
        success { echo 'Toutes les combinaisons de la matrice Jenkins ont reussi !' }
        failure { echo 'Au moins une cellule de la matrice Jenkins a echoue.' }
    }
}
