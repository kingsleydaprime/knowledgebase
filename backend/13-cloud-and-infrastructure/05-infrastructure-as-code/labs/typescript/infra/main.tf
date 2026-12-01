# Mama Put's database and its network, described instead of made by hand. Terraform compares this file with
# what exists (and with its state file), and plans the changes that would make them match.
terraform {
  required_providers {
    docker = { source = "kreuzwerker/docker", version = "~> 3.0" }
  }
}

# On a laptop the "cloud" is podman, through its Docker-compatible socket; on AWS this would be the aws provider.
provider "docker" {
  host = var.docker_host
}

variable "docker_host" { type = string }
variable "postgres_version" {
  type    = string
  default = "18-alpine"
}
variable "db_port" {
  type    = number
  default = 25432
}

resource "docker_network" "mama_put" {
  name = "mama-put-lab"
}

resource "docker_image" "postgres" {
  name         = "docker.io/library/postgres:${var.postgres_version}"
  keep_locally = true
}

resource "docker_container" "db" {
  name  = "mama-put-lab-db"
  image = docker_image.postgres.image_id
  env   = ["POSTGRES_PASSWORD=lab-only", "POSTGRES_DB=mama_put"]
  networks_advanced { name = docker_network.mama_put.name }
  ports {
    internal = 5432
    external = var.db_port
    ip       = "127.0.0.1"
  }
}

output "database_url" {
  value     = "postgres://postgres:lab-only@127.0.0.1:${var.db_port}/mama_put"
  sensitive = true
}
