// Jenkins pipeline for the task API: same checks as the GitHub Actions workflow.
// Jenkins runs in a container that uses the host's Docker daemon, so build containers
// share the Jenkins volume with --volumes-from instead of mounting $WORKSPACE.
pipeline {
    agent any

    options {
        timestamps()
        timeout(time: 20, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '20'))
        disableConcurrentBuilds()
    }

    environment {
        IMAGE         = "task-api:jenkins-${env.BUILD_NUMBER}"
        TRIVY_VERSION = '0.76.2'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Tests') {
            steps {
                sh '''
                    docker run --rm --volumes-from "$(hostname)" -w "$WORKSPACE" python:3.12-slim \
                      sh -c "pip install --quiet --no-cache-dir -r requirements-dev.txt && pytest -v --junitxml=report.xml"
                '''
            }
            post {
                always {
                    junit 'report.xml'
                }
            }
        }

        stage('Build image') {
            steps {
                sh 'docker build -t "$IMAGE" .'
            }
        }

        stage('Scan with Trivy') {
            steps {
                sh '''
                    docker run --rm -v /var/run/docker.sock:/var/run/docker.sock aquasec/trivy:$TRIVY_VERSION \
                      image --no-progress --severity CRITICAL,HIGH --ignore-unfixed --exit-code 1 "$IMAGE"
                '''
            }
        }

        stage('Smoke test') {
            steps {
                sh '''
                    docker run -d --name "api-$BUILD_NUMBER" "$IMAGE"
                    for i in $(seq 1 15); do
                      if docker exec "api-$BUILD_NUMBER" python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')" 2>/dev/null; then
                        echo "API is healthy"
                        exit 0
                      fi
                      sleep 2
                    done
                    echo "API did not become healthy"
                    docker logs "api-$BUILD_NUMBER"
                    exit 1
                '''
            }
            post {
                always {
                    sh 'docker rm -f "api-$BUILD_NUMBER" || true'
                }
            }
        }
    }

    post {
        always {
            sh 'docker rmi "$IMAGE" || true'
        }
    }
}
