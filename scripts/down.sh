#!/usr/bin/env bash
# Borra todo. El orden importa: CloudFront, Ingress (ALB), cluster y por ultimo el bucket de estado.
set -euo pipefail
cd "$(dirname "$0")/.."
export AWS_REGION=us-east-2
BUCKET=$(terraform -chdir=infra/bootstrap output -raw bucket)
init() { terraform -chdir="$1" init -input=false -reconfigure -backend-config="bucket=$BUCKET" -backend-config="region=$AWS_REGION"; }
init infra/main; init infra/edge
SNS=$(terraform -chdir=infra/main output -raw sns_arn)
terraform -chdir=infra/edge destroy -auto-approve -var "sns_arn=$SNS"
aws eks update-kubeconfig --name fixcel --region "$AWS_REGION"
kubectl -n fixcel delete ingress fixcel --ignore-not-found --timeout=300s
for _ in $(seq 40); do aws elbv2 describe-load-balancers --names fixcel-alb >/dev/null 2>&1 || break; sleep 10; done
sleep 30
terraform -chdir=infra/main destroy -auto-approve
terraform -chdir=infra/bootstrap destroy -auto-approve
aws logs delete-log-group --log-group-name /aws/eks/fixcel/cluster 2>/dev/null || true

echo "--- Verificacion (todo debe salir vacio)"
aws eks list-clusters --query clusters
aws rds describe-db-instances --query 'DBInstances[].DBInstanceIdentifier'
aws rds describe-db-snapshots --query 'DBSnapshots[].DBSnapshotIdentifier'
aws elbv2 describe-load-balancers --query 'LoadBalancers[].LoadBalancerName'
aws ec2 describe-nat-gateways --filter Name=state,Values=available,pending --query 'NatGateways[].NatGatewayId'
aws ec2 describe-volumes --query 'Volumes[].VolumeId'
aws cloudfront list-distributions --query 'DistributionList.Items[].Id'
