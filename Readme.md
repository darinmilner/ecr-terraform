Detailed Permission Breakdown by Component
1. ECR Permissions (Docker Push & Pull)
Permission	Purpose
ecr:GetAuthorizationToken	Authenticate Docker client to ECR
ecr:UploadLayerPart	Upload Docker image layers
ecr:CompleteLayerUpload	Complete the layer upload process
ecr:InitiateLayerUpload	Start a new layer upload session
ecr:PutImage	Push the Docker image manifest
ecr:BatchCheckLayerAvailability	Check which layers already exist
ecr:BatchGetImage	Pull images (for verification)
ecr:DescribeRepositories	List and describe ECR repositories
ecr:CreateRepository	Create ECR repo (if using Terraform or first-time setup)
2. ECS Permissions (Task Definition & Service Management)
Permission	Purpose
ecs:DescribeServices	Get current service details (task definition ARN)
ecs:DescribeTaskDefinition	Retrieve current task definition to modify it
ecs:RegisterTaskDefinition	Create new task definition revision
ecs:UpdateService	Deploy new task definition to service
ecs:ListServices	List services in cluster (for debugging)
ecs:ListTasks	List running tasks (for verification)
ecs:DescribeTasks	Get task details (for status checks)
ecs:RunTask	Manually run tasks (optional)
ecs:StopTask	Stop tasks (optional, for cleanup)
3. CloudWatch Logs Permissions (Container Logging)
Permission	Purpose
logs:CreateLogGroup	Create log group for container logs
logs:CreateLogStream	Create log stream for each task
logs:PutLogEvents	Send container logs to CloudWatch
logs:DescribeLogGroups	Check log group existence
4. IAM Permissions (Role Passing)
Permission	Purpose
iam:PassRole	Allow ECS to assume the execution and task roles
Important: The iam:PassRole permission must be scoped to the specific IAM roles you created for ECS:

ECS task execution role (pulls from ECR, writes logs)

ECS task role (what your application needs)

5. CloudWatch Permissions (Container Insights - Optional)
Permission	Purpose
cloudwatch:PutMetricData	Enable ECS Container Insights (if enabled)