
pipeline {
    agent any

    stages {
        stage('Build Docker Image') {
            steps {
                bat 'docker build -t rpg-inventory .'
            }
        }

        stage('Check Database Data') {
            steps {
                bat 'docker run --rm -e DATABASE_NAME=test_inventory.db rpg-inventory python -c "from src.database.connection import get_connection; db=get_connection(); print(db.execute(\\'SELECT itemId, itemName, stackable FROM item WHERE itemId = 2\\').fetchone()); db.close()"'

                bat 'docker run --rm -e DATABASE_NAME=test_inventory.db rpg-inventory python -c "from src.database.connection import get_connection; db=get_connection(); print(db.execute(\\'SELECT itemId, itemName, itemWeight FROM item WHERE itemId IN (1,5)\\').fetchall()); db.close()"'
            }
        }

        stage('Prepare Reports') {
            steps {
                bat 'if not exist reports mkdir reports'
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
    }

    post {
        always {
            junit allowEmptyResults: false, testResults: 'reports/*.xml'
        }
    }
}
