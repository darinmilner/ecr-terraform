variable "app_name" {
    default = "my-app"
}

variable "container_port" { 
    default = 80
}

variable "health_check_path" { 
    default = "/" 
}

variable "enable_deletion_protection" { 
    default = false 
}

variable "tags" {
     type = map(string)
}