pipeline {
    agent any

    options {
        disableConcurrentBuilds()
        skipDefaultCheckout()
    }

    stages {
        stage('Checkout Source Code') {
            steps {
                checkout scm
            }
        }

        stage('Validate Application') {
            steps {
                bat '''
                    if not exist Dockerfile exit /b 1
                    if not exist demo\\index.html exit /b 1
                '''
            }
        }

        stage('Verify Private Cloud') {
            steps {
                bat '''
                    C:\\Cloud_Project\\venv\\Scripts\\python.exe -c "import sys; sys.path.insert(0, r'C:\\Cloud_Project'); from services.private_cloud import get_docker_status; r = get_docker_status(); print(r); sys.exit(0 if r['success'] else 1)"
                '''
            }
        }
    }

    post {
        success {
            echo 'Pipeline validation successful'
        }

        failure {
            echo 'Pipeline failed. Check console output.'
        }
    }
}