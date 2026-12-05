locals {
  name      = "fixcel"
  servicios = toset(["repuestos", "ordenes", "notificaciones"])
  tags      = { Proyecto = "AP10", Alumno = "huapaya-axel" }
}

data "aws_availability_zones" "az" { state = "available" }

module "vpc" {
  source  = "terraform-aws-modules/vpc/aws"
  version = "~> 6.0"

  name               = local.name
  cidr               = "10.20.0.0/16"
  azs                = slice(data.aws_availability_zones.az.names, 0, 2)
  public_subnets     = ["10.20.0.0/24", "10.20.1.0/24"]
  private_subnets    = ["10.20.16.0/20", "10.20.32.0/20"]
  enable_nat_gateway = true
  single_nat_gateway = true

  public_subnet_tags  = { "kubernetes.io/role/elb" = "1" }
  private_subnet_tags = { "kubernetes.io/role/internal-elb" = "1" }
}
