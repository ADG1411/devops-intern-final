# Terraform Configuration for DevOps Infrastructure
# Author: Abhi Gabani
# Description: Infrastructure as Code for complete DevOps setup

terraform {
  required_version = ">= 1.0"
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

# Variables
variable "environment" {
  description = "Environment name (dev, staging, prod)"
  type        = string
  default     = "dev"
}

variable "app_name" {
  description = "Application name"
  type        = string
  default     = "devops-intern-app"
}

# Local Docker Setup
provider "docker" {}

# Docker network for services
resource "docker_network" "devops_network" {
  name = "${var.app_name}-network"
}

# Application container
resource "docker_container" "devops_app" {
  name  = "${var.app_name}-${var.environment}"
  image = "hello-devops:latest"
  
  ports {
    internal = 5000
    external = 5000
  }
  
  networks_advanced {
    name = docker_network.devops_network.name
  }
  
  env = [
    "ENVIRONMENT=${var.environment}",
    "PORT=5000"
  ]
  
  restart = "unless-stopped"
}

# Prometheus container
resource "docker_container" "prometheus" {
  name  = "prometheus-${var.environment}"
  image = "prom/prometheus:latest"
  
  ports {
    internal = 9090
    external = 9090
  }
  
  networks_advanced {
    name = docker_network.devops_network.name
  }
  
  volumes {
    host_path      = "${path.cwd}/monitoring/prometheus.yml"
    container_path = "/etc/prometheus/prometheus.yml"
    read_only      = true
  }
  
  command = [
    "--config.file=/etc/prometheus/prometheus.yml",
    "--storage.tsdb.path=/prometheus",
    "--web.console.libraries=/etc/prometheus/console_libraries",
    "--web.console.templates=/etc/prometheus/consoles",
    "--storage.tsdb.retention.time=200h",
    "--web.enable-lifecycle"
  ]
}

# Grafana container
resource "docker_container" "grafana" {
  name  = "grafana-${var.environment}"
  image = "grafana/grafana:latest"
  
  ports {
    internal = 3000
    external = 3000
  }
  
  networks_advanced {
    name = docker_network.devops_network.name
  }
  
  env = [
    "GF_SECURITY_ADMIN_PASSWORD=admin123",
    "GF_USERS_ALLOW_SIGN_UP=false"
  ]
}

# Outputs
output "app_url" {
  description = "Application URL"
  value       = "http://localhost:5000"
}

output "prometheus_url" {
  description = "Prometheus URL"
  value       = "http://localhost:9090"
}

output "grafana_url" {
  description = "Grafana URL"
  value       = "http://localhost:3000"
}

output "grafana_credentials" {
  description = "Grafana login credentials"
  value       = "admin/admin123"
  sensitive   = true
}