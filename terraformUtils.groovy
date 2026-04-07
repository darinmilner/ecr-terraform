def installTerraform() {
    sh '''
        if ! command -v terraform &> /dev/null; then
            echo "Terraform not found. Installing..."
            if command -v apt-get &> /dev/null; then
                curl -fsSL https://apt.releases.hashicorp.com/gpg | sudo apt-key add -
                sudo apt-add-repository "deb [arch=amd64] https://apt.releases.hashicorp.com $(lsb_release -cs) main"
                sudo apt-get update && sudo apt-get install -y terraform
            else
                echo "Unsupported OS for automatic Terraform installation. Please install manually."
                exit 1
            fi
        else
            echo "Terraform already installed."
        fi
    '''
}

def terraformInit(String path, String backendConfig = '') {
    dir(path) {
        sh "terraform init ${backendConfig}"
    }
}

def terraformValidate(String path) {
    dir(path) {
        sh 'terraform validate'
    }
}

def terraformPlan(String path, boolean detailed = false, String varArgs = '') {
    dir(path) {
        def planCmd = "terraform plan -no-color ${varArgs}"
        if (detailed) planCmd += ' -detailed-exitcode'
        return sh(script: planCmd, returnStdout: true)
    }
}

def terraformApply(String path, String varArgs = '') {
    dir(path) {
        sh "terraform apply -auto-approve ${varArgs}"
    }
}

def terraformOutput(String path, String outputName) {
    dir(path) {
        return sh(script: "terraform output -raw ${outputName}", returnStdout: true).trim()
    }
}