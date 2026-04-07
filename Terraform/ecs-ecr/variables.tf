variable "target_group_arn" {
  default = null
  description = "ARN of the ALB target group (optional)"
}
# variables.tf
variable "aws_region" {
  default = "us-east-1"
}

variable "environment" {
  default = "dev"
}

variable "app_name" {
  default = "my-app"
}

variable "container_port" {
  default = "8000"
}
