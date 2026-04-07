resource "aws_ecs_service" "app" {
  name            = "${var.app_name}-service"
  cluster         = aws_ecs_cluster.main.id
  task_definition = aws_ecs_task_definition.app.arn
  desired_count   = 1
  launch_type     = "FARGATE"

  network_configuration {
    subnets          = data.aws_subnets.public.id   # from data source
    security_groups  = [data.aws_security_group.ecs_tasks.id]
    assign_public_ip = true   # If using public subnets without NAT; otherwise false
  }

  dynamic "load_balancer" {
    for_each = var.target_group_arn != null ? [1] : []
    content {
      target_group_arn = var.target_group_arn
      container_name   = var.app_name
      container_port   = var.container_port
    }
  }

  depends_on = [aws_ecs_task_definition.app]
}

# ecr.tf
resource "aws_ecr_repository" "app" {
  name                 = var.app_name
  image_tag_mutability = "MUTABLE"
  force_delete         = true # optional: allows non-empty repo deletion

  image_scanning_configuration {
    scan_on_push = true
  }
}


# (Add custom policy attachments if needed)
# resource "aws_iam_role_policy" "custom" {
#   role   = aws_iam_role.ecs_task_role.name
#   policy = data.aws_iam_policy_document.custom_policy.json
# }

resource "aws_ecs_cluster" "main" {
  name = "${var.app_name}-cluster"

  setting {
    name  = "containerInsights"
    value = "enabled"
  }
}

# CloudWatch log group for container logs
resource "aws_cloudwatch_log_group" "ecs_tasks" {
  name              = "/ecs/${var.app_name}"
  retention_in_days = 30
}

# Task definition
resource "aws_ecs_task_definition" "app" {
  family                   = "${var.app_name}-task"
  network_mode             = "awsvpc"
  requires_compatibilities = ["FARGATE"]
  cpu                      = "256" # 0.25 vCPU
  memory                   = "512" # 512 MB
  execution_role_arn       = aws_iam_role.ecs_task_execution_role.arn
  task_role_arn            = aws_iam_role.ecs_task_role.arn

  container_definitions = jsonencode([
    {
      name  = var.app_name
      image = "${aws_ecr_repository.app.repository_url}:latest"
      portMappings = [
        {
          containerPort = 80
          protocol      = "tcp"
        }
      ]
      logConfiguration = {
        logDriver = "awslogs"
        options = {
          "awslogs-group"         = aws_cloudwatch_log_group.ecs_tasks.name
          "awslogs-region"        = var.aws_region
          "awslogs-stream-prefix" = "ecs"
        }
      }
      essential = true
    }
  ])
}
