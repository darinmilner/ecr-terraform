terraform {
  backend "s3" {
    # Partial configuration – values will be provided during init
    key = "terraform/backend/terraform.tfstate"
  }
}