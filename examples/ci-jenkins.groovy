pipeline {
  agent any
  stages {
    stage('JSONSmith') {
      steps { sh 'pip install -e . pytest && pytest -q' }
    }
  }
}
