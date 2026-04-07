// Jenkinsfile
pipeline {
    agent any

    parameters {
        booleanParam(
            name: 'DEPLOY_NETWORK',
            defaultValue: false,
            description: 'Deploy Network module (VPC, subnets, security groups)'
        )
        booleanParam(
            name: 'DEPLOY_ECS_ECR',
            defaultValue: false,
            description: 'Deploy ECS/ECR module (cluster, task definition, service, repository)'
        )
        booleanParam(
            name: 'BUILD_AND_DEPLOY_APP',
            defaultValue: false,
            description: 'Build Docker image, push to ECR, and deploy to Fargate'
        )
        booleanParam(
            name: 'AUTO_APPROVE',
            defaultValue: false,
            description: 'Automatically apply Terraform changes without manual approval'
        )
        string(
            name: 'AWS_REGION',
            defaultValue: 'us-east-1',
            description: 'AWS region to deploy to'
        )
        string(
            name: 'IMAGE_TAG',
            defaultValue: '',
            description: 'Optional image tag (defaults to build number if empty)'
        )
        string(
            name: 'CLUSTER_NAME',
            defaultValue: 'my-fargate-cluster',
            description: 'ECS cluster name (for application deployment)'
        )
        string(
            name: 'SERVICE_NAME',
            defaultValue: 'my-service',
            description: 'ECS service name (for application deployment)'
        )
    }

    environment {
        TF_NETWORK_PATH = 'terraform/network'
        TF_ECS_ECR_PATH = 'terraform/ecs-ecr'
        AWS_REGION = "${params.AWS_REGION}"
        // Use provided tag or default to build number
        IMAGE_TAG = params.IMAGE_TAG ?: "${env.BUILD_NUMBER}"
        // Account ID will be fetched from AWS if needed
    }

    stages {
        stage('Prepare') {
            steps {
                script {
                    // Load utility files
                    script {
                        terraformUtils = load 'terraformUtils.groovy'
                        ecsUtils = load 'ecsUtils.groovy'
                    }

                    // Ensure required tools are installed
                    terraformUtils.installTerraform()
                    ecsUtils.installDocker()
                    
                    // Check AWS CLI and jq
                    if (!commandExists('aws')) {
                        error 'AWS CLI is required but not installed on the agent.'
                    }
                    if (!commandExists('jq')) {
                        error 'jq is required but not installed on the agent.'
                    }
                    
                    // Fetch AWS account ID for ECR login
                    env.ACCOUNT_ID = sh(script: 'aws sts get-caller-identity --query "Account" --output text', returnStdout: true).trim()
                    env.ECR_REPO = "${env.ACCOUNT_ID}.dkr.ecr.${env.AWS_REGION}.amazonaws.com/my-app"
                }
            }
        }

        stage('Deploy Network') {
            when {
                expression { params.DEPLOY_NETWORK == true }
            }
            steps {
                script {
                    terraformUtils.terraformInit(TF_NETWORK_PATH)
                    def plan = terraformUtils.terraformPlan(TF_NETWORK_PATH, false)
                    echo plan
                    if (!params.AUTO_APPROVE) {
                        input message: 'Apply the Network module?', ok: 'Apply'
                    }
                    terraformUtils.terraformApply(TF_NETWORK_PATH)
                }
            }
        }

        stage('Deploy ECS/ECR') {
            when {
                expression { params.DEPLOY_ECS_ECR == true }
            }
            steps {
                script {
                    terraformUtils.terraformInit(TF_ECS_ECR_PATH)
                    def plan = terraformUtils.terraformPlan(TF_ECS_ECR_PATH, false)
                    echo plan
                    if (!params.AUTO_APPROVE) {
                        input message: 'Apply the ECS/ECR module?', ok: 'Apply'
                    }
                    terraformUtils.terraformApply(TF_ECS_ECR_PATH)
                }
            }
        }

        stage('Login to ECR') {
            when {
                expression { params.BUILD_AND_DEPLOY_APP == true }
            }
            steps {
                script {
                    ecsUtils.ecrLogin(env.AWS_REGION, env.ACCOUNT_ID)
                }
            }
        }

        stage('Build and Push Image') {
            when {
                expression { params.BUILD_AND_DEPLOY_APP == true }
            }
            steps {
                script {
                    ecsUtils.buildAndPush(env.ECR_REPO, env.IMAGE_TAG, '.')
                }
            }
        }

        stage('Deploy to Fargate') {
            when {
                expression { params.BUILD_AND_DEPLOY_APP == true }
            }
            steps {
                script {
                    // Ensure the cluster and service exist (they should have been created by Terraform or already exist)
                    ecsUtils.deployWithTag(
                        env.ECR_REPO,
                        env.IMAGE_TAG,
                        params.CLUSTER_NAME,
                        params.SERVICE_NAME,
                        env.AWS_REGION
                    )
                }
            }
        }
    }

    post {
        always {
            cleanWs()
        }
    }
}

def commandExists(String cmd) {
    return sh(script: "command -v ${cmd}", returnStatus: true) == 0
}