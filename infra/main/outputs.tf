output "cluster" { value = module.eks.cluster_name }
output "db_host" { value = aws_db_instance.db.address }
output "queue_url" { value = aws_sqs_queue.avisos.url }
output "dlq_url" { value = aws_sqs_queue.dlq.url }
output "registro" { value = split("/", aws_ecr_repository.svc["ordenes"].repository_url)[0] }
output "sns_arn" { value = aws_sns_topic.alertas.arn }
output "github_role_arn" { value = aws_iam_role.github.arn }
