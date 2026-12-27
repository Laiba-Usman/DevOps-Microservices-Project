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

        stage('UI Unit Tests') {
            steps {
                dir('src/ui') {
                    sh './mvnw -B -Dtest=AsciiArtWebFilterTest,TopologyServiceTest test'
                }
            }
            post {
                always {
                    junit allowEmptyResults: false,
                        testResults: 'src/ui/target/surefire-reports/TEST-*.xml'
                }
            }
        }

        stage('Cart Unit Tests') {
            steps {
                dir('src/cart') {
                    sh './mvnw -B -Dtest=CartsControllerTests test'
                }
            }
            post {
                always {
                    junit allowEmptyResults: false,
                        testResults: 'src/cart/target/surefire-reports/TEST-*.xml'
                }
            }
        }

        stage('Orders Unit Tests') {
            steps {
                dir('src/orders') {
                    sh './mvnw -B -Dtest=OrdersMetricsTests test'
                }
            }
            post {
                always {
                    junit allowEmptyResults: false,
                        testResults: 'src/orders/target/surefire-reports/TEST-*.xml'
                }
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
            echo 'All unit tests passed and five microservice images were pushed successfully.'
        }
        failure {
            echo 'Pipeline failed. Check the stage console output.'
        }
    }
}
