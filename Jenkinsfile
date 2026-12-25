pipeline {
    agent any

    environment {
        DOCKERHUB_USER = 'laibausman'
        IMAGE_TAG = "${BUILD_NUMBER}"
    }

    stages {
        stage('Code Checkout') {
            steps {
                git branch: 'main',
                    url: 'https://github.com/Laiba-Usman/DevOps-Microservices-Project.git'
            }
        }

        stage('Source Validation') {
            steps {
                sh '''
                    set -e
                    for service in ui cart catalog orders checkout; do
                        test -f src/$service/Dockerfile
                        echo "$service Dockerfile verified"
                    done
                '''
            }
        }

        stage('Docker Image Build') {
            steps {
                sh '''
                    set -e
                    for service in ui cart catalog orders checkout; do
                        docker build \
                          -t laibausman/retail-$service:$BUILD_NUMBER \
                          -t laibausman/retail-$service:latest \
                          src/$service
                    done
                '''
            }
        }

        stage('DockerHub Login and Push') {
            steps {
                withCredentials([usernamePassword(
                    credentialsId: 'dockerhub-creds',
                    usernameVariable: 'DH_USER',
                    passwordVariable: 'DH_TOKEN'
                )]) {
                    sh '''
                        set -e
                        echo "$DH_TOKEN" | docker login \
                          -u "$DH_USER" --password-stdin

                        for service in ui cart catalog orders checkout; do
                            docker push laibausman/retail-$service:$BUILD_NUMBER
                            docker push laibausman/retail-$service:latest
                        done

                        docker logout
                    '''
                }
            }
        }

        stage('Image Verification') {
            steps {
                sh '''
                    set -e
                    docker images | grep 'laibausman/retail-'
                '''
            }
        }
    }

    post {
        success {
            echo 'All five microservice images built and pushed successfully.'
        }
        failure {
            echo 'Pipeline failed. Check the stage console output.'
        }
    }
}
