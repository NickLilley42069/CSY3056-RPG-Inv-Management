
pipeline {
    agent any

    stages {
        stage('Build Docker Image') {
            steps {
                bat 'docker build -t rpg-inventory .'
            }
        }

        stage('Prepare Reports') {
            steps {
                bat 'if exist reports rmdir /s /q reports'
                bat 'mkdir reports'
            }
        }

        // Full testing suite
        stage('Run Tests') {
            steps {
                bat 'docker run --rm -e DATABASE_NAME=test_inventory.db -v "%WORKSPACE%/reports:/app/reports" rpg-inventory python -m pytest -v --junitxml=/app/reports/inventory-results.xml'
            }
        }

        // Inventory Management Tests
        stage('Inventory Management Tests') {
            steps {
                bat 'docker run --rm -e DATABASE_NAME=test_inventory.db -v "%WORKSPACE%/reports:/app/reports" rpg-inventory python -m pytest tests/test_invManagement.py -v --junitxml=/app/reports/invManagement-results.xml'
            }
        }

        // Inventory Capacity Tests
        stage('Inventory Capacity Tests') {
            steps {
                bat 'docker run --rm -e DATABASE_NAME=test_inventory.db -v "%WORKSPACE%/reports:/app/reports" rpg-inventory python -m pytest tests/test_capacity.py -v --junitxml=/app/reports/capacity-results.xml'
            }
        }

        // Equipment Management Tests
        stage('Equipment Management Tests') {
            steps {
                bat 'docker run --rm -e DATABASE_NAME=test_inventory.db -v "%WORKSPACE%/reports:/app/reports" rpg-inventory python -m pytest tests/test_equipment.py -v --junitxml=/app/reports/equipment-results.xml'
            }
        }
        stage('Package Release') {
            steps {
                bat 'docker run --rm -v "%WORKSPACE%:/app" rpg-inventory python scripts/build_release.py'
            }
        }
        stage('Archive Release') {
            steps {
                archiveArtifacts artifacts: 'dist/*.zip',
                                fingerprint: true
            }
        }
        stage('Build Release Image') {
            steps {
                bat 'docker build -t rpg-inventory:v1 .'
            }
        }
    }

    post {
        always {
            junit allowEmptyResults: false,
                  testResults: 'reports/inventory-results.xml'

            archiveArtifacts artifacts: 'reports/*.xml',
                             allowEmptyArchive: false
        }
    }
}