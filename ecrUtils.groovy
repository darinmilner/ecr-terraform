def installDocker() {
    sh '''
        if ! command -v docker &> /dev/null; then
            echo "Docker not found. Installing..."
            if command -v apt-get &> /dev/null; then
                sudo apt-get update -y
                sudo apt-get install -y docker.io
                sudo systemctl start docker
                sudo systemctl enable docker
            elif command -v yum &> /dev/null; then
                sudo yum install -y docker
                sudo service docker start
                sudo chkconfig docker on
            else
                echo "Unsupported OS for automatic Docker installation"
                exit 1
            fi
            sudo usermod -aG docker jenkins
            echo "Docker installed and user added to docker group"
        else
            echo "Docker already installed."
        fi
    '''
}

def ecrLogin(region, accountId) {
    retry(3) {
        sh """
            aws ecr get-login-password --region ${region} | \
            docker login --username AWS --password-stdin ${accountId}.dkr.ecr.${region}.amazonaws.com
        """
    }
}

def buildAndPush(ecrRepo, imageTag, dockerfilePath = '.') {
    sh """
        docker build -t ${ecrRepo}:${imageTag} ${dockerfilePath}
        docker push ${ecrRepo}:${imageTag}
        docker tag ${ecrRepo}:${imageTag} ${ecrRepo}:latest
        docker push ${ecrRepo}:latest
    """
}

def deployWithTag(ecrRepo, imageTag, cluster, service, region) {
    retry(2) {
        script {
            def currentTaskDefArn = sh(script: """
                aws ecs describe-services \
                    --cluster ${cluster} \
                    --services ${service} \
                    --query 'services[0].taskDefinition' \
                    --output text \
                    --region ${region}
            """, returnStdout: true).trim()
            
            if (!currentTaskDefArn || currentTaskDefArn == 'None') {
                error "Failed to get current task definition for service ${service}"
            }
            
            def family = sh(script: """
                aws ecs describe-task-definition \
                    --task-definition ${currentTaskDefArn} \
                    --query 'taskDefinition.family' \
                    --output text \
                    --region ${region}
            """, returnStdout: true).trim()
            
            def updatedTaskDefJson = sh(script: """
                aws ecs describe-task-definition \
                    --task-definition ${currentTaskDefArn} \
                    --query 'taskDefinition' \
                    --region ${region} \
                    | jq --arg image "${ecrRepo}:${imageTag}" \
                        '.containerDefinitions[0].image = \$image | 
                         del(.taskDefinitionArn, .revision, .status, .requiresAttributes, .compatibilities)'
            """, returnStdout: true).trim()
            
            def newTaskDefArn = sh(script: """
                echo '${updatedTaskDefJson}' | \
                aws ecs register-task-definition \
                    --cli-input-json '${updatedTaskDefJson}' \
                    --region ${region} \
                    --query 'taskDefinition.taskDefinitionArn' \
                    --output text
            """, returnStdout: true).trim()
            
            sh """
                aws ecs update-service \
                    --cluster ${cluster} \
                    --service ${service} \
                    --task-definition ${newTaskDefArn} \
                    --region ${region}
            """
            
            sh """
                aws ecs wait services-stable \
                    --cluster ${cluster} \
                    --services ${service} \
                    --region ${region}
            """
            
            echo "Service ${service} updated successfully with image tag: ${imageTag}"
        }
    }
}