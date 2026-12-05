variable "region" { default = "us-east-1" }
variable "correo" { type = string }
variable "github_repo" {
  type        = string
  description = "usuario/repositorio, ej. Axel-Huapaya/oas-final-huapaya"
}
variable "crear_oidc" {
  description = "false si la cuenta ya tiene el proveedor OIDC de GitHub"
  default     = true
}
variable "tipo_nodo" { default = "t3.small" }
