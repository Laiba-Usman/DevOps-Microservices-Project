
pipeline {
    agent any

    parameters {
        booleanParam(
            name: 'PERFORM_CLEANUP',
            defaultValue: false,
            description: 'Enable to remove Retail Store application and monitoring resources after a 2-minute delay.'
        )
    }

    environment {
        DOCKERHUB_USER = 'laibausman'
        IMAGE_TAG = "${BUILD_NUMBER}"
        KUBECONFIG = '/var/lib/jenkins/.kube/config'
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

        stage('Code Build') {
            steps {
                sh '''
                    set -e
                    for service in ui cart orders; do
                        docker build --target build-env -t laibausman/retail-$service:$BUILD_NUMBER src/$service
                    done
                    docker build --target build-env -t laibausman/retail-catalog:$BUILD_NUMBER src/catalog
                    docker build --target build -t laibausman/retail-checkout:$BUILD_NUMBER src/checkout
                    echo 'All five microservices compiled successfully.'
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

        stage('Selenium Functional Testing') {
            environment {
                APP_URL = 'http://172.31.9.228:5000/'
                SELENIUM_URL = 'http://127.0.0.1:4444'
            }
            steps {
                sh '''
                    set -e
                    mkdir -p functional-tests/reports

                    /var/lib/jenkins/selenium-venv/bin/pytest \
                        -v functional-tests \
                        --junitxml=functional-tests/reports/selenium-results.xml
                '''
            }
            post {
                always {
                    junit allowEmptyResults: true,
                        testResults: 'functional-tests/reports/selenium-results.xml'

                    archiveArtifacts artifacts: 'functional-tests/screenshots/*.png',
                        allowEmptyArchive: true
                }
            }
        }

        stage('Deploy to Kubernetes') {
            steps {
                sh '''
                    set -e

                    echo "Deploying microservices to Kubernetes..."

                    kubectl set image deployment/ui \
                        ui=laibausman/retail-ui:${BUILD_NUMBER}

                    kubectl set image deployment/carts \
                        carts=laibausman/retail-cart:${BUILD_NUMBER}

                    kubectl set image deployment/catalog \
                        catalog=laibausman/retail-catalog:${BUILD_NUMBER}

                    kubectl set image deployment/orders \
                        orders=laibausman/retail-orders:${BUILD_NUMBER}

                    kubectl set image deployment/checkout \
                        checkout=laibausman/retail-checkout:${BUILD_NUMBER}

                    echo "Waiting for rollout completion..."

                    kubectl rollout status deployment/ui --timeout=300s
                    kubectl rollout status deployment/carts --timeout=300s
                    kubectl rollout status deployment/catalog --timeout=300s
                    kubectl rollout status deployment/orders --timeout=300s
                    kubectl rollout status deployment/checkout --timeout=300s

                    echo "All five microservices deployed successfully."
                '''
            }
        }
        stage('Cleanup') {
            when {
                expression { params.PERFORM_CLEANUP }
            }
            steps {
                echo 'Cleanup enabled. Waiting 2 minutes before resource removal...'
                sleep time: 2, unit: 'MINUTES'

                sh '''
                    set +e

                    echo "Removing Retail Store Kubernetes resources..."
                    kubectl delete -f kubernetes/retail-store-kubernetes.yaml --ignore-not-found=true
                    kubectl delete hpa ui --ignore-not-found=true
                    kubectl delete pvc catalog-mysql-data orders-postgresql-data orders-rabbitmq-data -n default --ignore-not-found=true

                    echo "Removing Prometheus and Grafana..."
                    helm uninstall prometheus -n monitoring
                    kubectl delete namespace monitoring --ignore-not-found=true

                    echo "Removing Retail Store Docker images..."
                    for service in ui cart catalog orders checkout; do
                        docker images -q "laibausman/retail-$service" | sort -u | xargs -r docker image rm -f
                    done

                    echo "Application and monitoring cleanup completed."
                '''
            }
        }
    }

    post {
        success {
            echo 'All unit tests passed, five Docker images pushed, and Kubernetes deployment completed successfully.'
        }

        failure {
            echo 'Pipeline failed. Check the stage console output.'
        }
    }
}
