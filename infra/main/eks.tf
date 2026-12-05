module "eks" {
  source  = "terraform-aws-modules/eks/aws"
  version = "~> 21.0"

  name                                     = local.name
  kubernetes_version                       = "1.36"
  endpoint_public_access                   = true
  enable_cluster_creator_admin_permissions = true
  create_kms_key                           = false
  encryption_config                        = null

  vpc_id     = module.vpc.vpc_id
  subnet_ids = module.vpc.private_subnets

  addons = {
    vpc-cni                = { before_compute = true }
    eks-pod-identity-agent = { before_compute = true }
    kube-proxy             = {}
    coredns                = {}
    metrics-server         = {}
  }

  eks_managed_node_groups = {
    base = {
      instance_types = [var.tipo_nodo]
      min_size       = 2
      desired_size   = 3 # t3.small admite 11 pods: con 2 nodos el HPA no tendria sitio
      max_size       = 3
    }
  }

  access_entries = {
    github = {
      principal_arn = aws_iam_role.github.arn
      policy_associations = {
        deploy = {
          policy_arn   = "arn:aws:eks::aws:cluster-access-policy/AmazonEKSEditPolicy"
          access_scope = { type = "namespace", namespaces = ["fixcel"] }
        }
      }
    }
  }
}

# --- Identidades de los pods (Pod Identity) ---
module "id_lbc" {
  source  = "terraform-aws-modules/eks-pod-identity/aws"
  version = "~> 2.0"

  name                            = "${local.name}-lbc"
  attach_aws_lb_controller_policy = true
  associations = {
    a = { cluster_name = module.eks.cluster_name, namespace = "kube-system", service_account = "aws-load-balancer-controller" }
  }
}

data "aws_iam_policy_document" "pods" {
  statement {
    actions = ["sts:AssumeRole", "sts:TagSession"]
    principals {
      type        = "Service"
      identifiers = ["pods.eks.amazonaws.com"]
    }
  }
}

locals {
  identidades = {
    eso = {
      namespace = "external-secrets", sa = "external-secrets"
      actions   = ["secretsmanager:GetSecretValue", "secretsmanager:DescribeSecret"]
      resources = [aws_secretsmanager_secret.db.arn]
    }
    ordenes = {
      namespace = "fixcel", sa = "ordenes"
      actions   = ["sqs:SendMessage"]
      resources = [aws_sqs_queue.avisos.arn]
    }
    notificaciones = {
      namespace = "fixcel", sa = "notificaciones"
      actions   = ["sqs:ReceiveMessage", "sqs:DeleteMessage"]
      resources = [aws_sqs_queue.avisos.arn]
    }
  }
}

resource "aws_iam_role" "pod" {
  for_each           = local.identidades
  name               = "${local.name}-${each.key}"
  assume_role_policy = data.aws_iam_policy_document.pods.json
}

resource "aws_iam_role_policy" "pod" {
  for_each = local.identidades
  role     = aws_iam_role.pod[each.key].id
  policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Action = each.value.actions, Resource = each.value.resources }]
  })
}

resource "aws_eks_pod_identity_association" "pod" {
  for_each        = local.identidades
  cluster_name    = module.eks.cluster_name
  namespace       = each.value.namespace
  service_account = each.value.sa
  role_arn        = aws_iam_role.pod[each.key].arn
}

resource "helm_release" "lbc" {
  name       = "aws-load-balancer-controller"
  namespace  = "kube-system"
  repository = "https://aws.github.io/eks-charts"
  chart      = "aws-load-balancer-controller"
  timeout    = 900
  values = [yamlencode({
    clusterName  = module.eks.cluster_name
    region       = var.region
    vpcId        = module.vpc.vpc_id
    replicaCount = 1
    defaultTags  = local.tags
  })]
  depends_on = [module.eks, module.vpc, module.id_lbc]
}

resource "helm_release" "eso" {
  name             = "external-secrets"
  namespace        = "external-secrets"
  create_namespace = true
  repository       = "https://charts.external-secrets.io"
  chart            = "external-secrets"
  timeout          = 900
  depends_on       = [helm_release.lbc, aws_eks_pod_identity_association.pod, aws_iam_role_policy.pod]
}
