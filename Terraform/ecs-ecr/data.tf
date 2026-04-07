# Data sources for network
data "aws_vpc" "main" {
  tags = {
    Name = "${var.app_name}-vpc"
  }
}

data "aws_subnets" "public" {
  filter {
    name   = "vpc-id"
    values = [data.aws_vpc.main.id]
  }
  tags = {
    Tier = "public"
  }
}

data "aws_security_group" "ecs_tasks" {
  name = "${var.app_name}-ecs-tasks-sg"
}

# Optional: data source for target group if you want to attach it to the service
# If you want the ECS service to optionally attach to a load balancer, you can pass the target group ARN as a variable,
# or fetch it by name if it's known. We'll keep a variable to allow optional attachment.
variable "target_group_arn" {
  default = null
}

# ECR repository (unchanged)
resource "aws_ecr_repository" "app" {
  name = var.app_name
  # ...
}

# ECS cluster
resource "aws_ecs_cluster" "main" {
  name = "${var.app_name}-cluster"
  setting {
    name  = "containerInsights"
    value = "enabled"
  }
}
