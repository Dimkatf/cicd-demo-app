pipeline {
    agent any

    parameters {
        string(name: 'REPO_URL', defaultValue: 'https://github.com/Dimkatf/cicd-demo-app.git', description: 'URL репозитория')
        string(name: 'GIT_BRANCH', defaultValue: 'master', description: 'Ветка для сборки')
        booleanParam(name: 'RUN_TESTS', defaultValue: true, description: 'Запускать ли тесты')
        booleanParam(name: 'DEPLOY', defaultValue: false, description: 'Разрешить локальный деплой')
        string(name: 'APP_PORT', defaultValue: '18080', description: 'Порт хоста для приложения')
    }

    environment {
        // Формируем уникальный тег для образа: номер сборки + короткий SHA
        IMAGE_TAG = "student-app:${env.BUILD_NUMBER}-${sh(script: 'git rev-parse --short HEAD', returnStdout: true).trim()}"
    }

    stages {
        stage('Checkout') {
            steps {
                git url: "${params.REPO_URL}", branch: "${params.GIT_BRANCH}"
                script {
                    echo "Ветка: ${params.GIT_BRANCH}"
                    echo "SHA коммита: ${sh(script: 'git rev-parse HEAD', returnStdout: true).trim()}"
                    echo "Номер сборки: ${env.BUILD_NUMBER}"
                }
            }
        }

        stage('Validate') {
            steps {
                script {
                    // Проверка на пустые строки
                    if (!params.REPO_URL?.trim() || !params.GIT_BRANCH?.trim()) {
                        error "Ошибка: REPO_URL или GIT_BRANCH не могут быть пустыми"
                    }
                    
                    // Проверка порта
                    def port = params.APP_PORT.toInteger()
                    if (port < 1024 || port > 65535) {
                        error "Ошибка: APP_PORT должен быть в диапазоне от 1024 до 65535"
                    }

                    // Проверка запрета деплоя без тестов
                    if (params.DEPLOY == true && params.RUN_TESTS == false) {
                        error "Ошибка: Запрещено развертывание (DEPLOY=true) без запуска тестов (RUN_TESTS=false)"
                    }

                    // Проверка обязательных файлов
                    def required = ['Dockerfile', 'ansible/deploy.yml', 'app.py', 'src', 'tests']
                    required.each { item ->
                        if (!fileExists(item)) { error "Отсутствует обязательный элемент: ${item}" }
                    }
                    echo "Валидация пройдена успешно."
                }
            }
        }

        stage('Lint') {
            steps {
                sh 'pip install flake8'
                sh 'flake8 src tests app.py'
            }
        }

        stage('Test') {
            when {
                expression { params.RUN_TESTS == true }
            }
            steps {
                sh 'pip install coverage'
                sh 'coverage run -m unittest discover -s tests -v'
                sh 'coverage xml -o coverage.xml'
                archiveArtifacts artifacts: 'coverage.xml', fingerprint: true
            }
        }

        stage('Build Image') {
            steps {
                script {
                    // Создаем build-info.txt
                    def sha = sh(script: 'git rev-parse HEAD', returnStdout: true).trim()
                    writeFile file: 'build-info.txt', text: "SHA: ${sha}\nВетка: ${params.GIT_BRANCH}\nСборка: ${env.BUILD_NUMBER}\nОбраз: ${env.IMAGE_TAG}\n"
                    
                    // Сборка Docker-образа
                    sh "docker build -t ${env.IMAGE_TAG} ."
                    
                    archiveArtifacts artifacts: 'build-info.txt', fingerprint: true
                }
            }
        }

        stage('Deploy') {
            when {
                expression { params.DEPLOY == true }
            }
            steps {
                sh "ansible-playbook ansible/deploy.yml --extra-vars 'image_tag=${env.IMAGE_TAG} app_port=${params.APP_PORT}'"
            }
        }

        stage('Verify') {
            when {
                expression { params.DEPLOY == true }
            }
steps {
                sh "curl --fail http://127.0.0.1:${params.APP_PORT}/health"
            }
        }
    }

         post {
        success {
            echo "Пайплайн успешно завершен."
        }
        failure {
            echo "Пайплайн упал. Проверьте логи стадий."
        }
    }
}
