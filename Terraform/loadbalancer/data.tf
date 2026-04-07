# Data sources to discover existing resources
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
