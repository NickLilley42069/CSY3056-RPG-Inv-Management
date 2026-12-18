pipeline {
    agent any

    stages {

        //this stage in the jenkins file is used to prepare the junit reports
        stage('Prepare Reports') {
            steps {
                bat 'if exist reports rmdir /s /q reports'
                bat 'mkdir reports'
            }
        }

        //builds the docker image used throughout the testing stages
        stage('Build Docker Image') {
            steps {
                bat 'docker build -t rpg-inventory .'
            }
        }
        //Security stage
        stage('Security Scan') {
            steps {
                bat 'docker run --rm rpg-inventory bandit -r src'
            }
        }


        //Each of the 4 stages below act as mandatory quality gates to run the 4 files built for testing - if these fail, the release will be blocked

        //Inventory Management Tests
        stage('Inventory Management Tests') {
            steps {
                bat 'docker run --rm -e DATABASE_NAME=test_inventory.db -v "%WORKSPACE%/reports:/app/reports" rpg-inventory python -m pytest tests/test_invManagement.py -m "not optional" -v --junitxml=/app/reports/invManagement-results.xml'
            }
        }

        //Inventory Capacity Tests
        stage('Inventory Capacity Tests') {
            steps {
                bat 'docker run --rm -e DATABASE_NAME=test_inventory.db -v "%WORKSPACE%/reports:/app/reports" rpg-inventory python -m pytest tests/test_capacity.py -m "not optional" -v --junitxml=/app/reports/capacity-results.xml'
            }
        }

        //Equipment Management Tests
        stage('Equipment Management Tests') {
            steps {
                bat 'docker run --rm -e DATABASE_NAME=test_inventory.db -v "%WORKSPACE%/reports:/app/reports" rpg-inventory python -m pytest tests/test_equipment.py -m "not optional" -v --junitxml=/app/reports/equipment-results.xml'
            }
        }

        //System testing stage for the tests in the test_system
        stage('System and Regression Tests') {
            steps {
                bat 'docker run --rm -e DATABASE_NAME=test_inventory.db -v "%WORKSPACE%/reports:/app/reports" rpg-inventory python -m pytest tests/test_system.py -m "not optional" -v --junitxml=/app/reports/system-results.xml'
            }
        }
        // Runs supplementary performance tests without blocking release
        stage('Optional Performance Tests') {
            steps {
                catchError(buildResult: 'UNSTABLE', stageResult: 'FAILURE') {
                    bat 'docker run --rm -e DATABASE_NAME=test_inventory.db -v "%WORKSPACE%/reports:/app/reports" rpg-inventory python -m pytest tests/ -m optional -v --junitxml=/app/reports/performance-results.xml'
                }
            }
        }

        //Package release is for packaging a zip file of the release inside of docker
        stage('Package Release') {
            steps {
                bat 'if exist dist rmdir /s /q dist'
                bat 'docker run --rm -v "%WORKSPACE%:/app" rpg-inventory python scripts/build_release.py'
            }
        }
        //validates the contents of the packaged software release before allowing it to be archived
        stage('Release Integrity') {
            steps {
                bat 'docker run --rm -v "%WORKSPACE%:/app" rpg-inventory python scripts/validate_release.py'
            }
        }

        //records build information to support release traceability
        stage('Build Metadata') {
            steps {
                bat 'echo Build Number: %BUILD_NUMBER% > build-info.txt'
                bat 'echo Job Name: %JOB_NAME% >> build-info.txt'
                bat 'echo Git Commit: %GIT_COMMIT% >> build-info.txt'
                bat 'date /t >> build-info.txt'
                bat 'time /t >> build-info.txt'
            }
        }

        //archive release is for storing the release in jenkins
        stage('Archive Release') {
            steps {
                archiveArtifacts artifacts: 'dist/*.zip, build-info.txt',
                                fingerprint: true
            }
        }
        //builds a docker image representing the finalised software release relevant to the build number
        stage('Build Release Image') {
            steps {
                bat 'docker tag rpg-inventory:latest rpg-inventory:v%BUILD_NUMBER%'
            }
        }
    }

    post {
        always {
            junit allowEmptyResults: true,
                testResults: 'reports/*.xml'

            archiveArtifacts artifacts: 'reports/*.xml',
                            allowEmptyArchive: true
        }

        //allows for a message to determine success
        success {
            echo 'Successfully'
        }
        //tells the tester to inspect the terminal if failed
        failure {
            echo 'Failed: inspect the terminal'
        }
        //message to inform the tester that the pipeline is unstable
        unstable {
            echo 'Unstable: investigate the problem'
        }
    }
}