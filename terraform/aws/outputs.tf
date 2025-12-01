output "api_endpoint" {
  description = "API Gateway endpoint URL"
  value       = "https://${aws_api_gateway_rest_api.api.id}.execute-api.${var.aws_region}.amazonaws.com/${aws_api_gateway_stage.dev.stage_name}/orders"
}

output "lambda_function_name" {
  description = "Lambda function name"
  value       = aws_lambda_function.order_processor.function_name
}

output "lambda_function_arn" {
  description = "Lambda function ARN"
  value       = aws_lambda_function.order_processor.arn
}

output "iam_role_used" {
  description = "IAM role used by Lambda"
  value       = data.aws_iam_role.lab_role.name
}

output "dynamodb_table_name" {
  description = "DynamoDB table name"
  value       = aws_dynamodb_table.orders.name
}

output "s3_bucket_name" {
  description = "S3 bucket name"
  value       = aws_s3_bucket.receipts.id
}

output "cloudwatch_log_group" {
  description = "CloudWatch log group name"
  value       = aws_cloudwatch_log_group.lambda_logs.name
}

output "test_command" {
  description = "Example curl command to test the API"
  value       = <<-EOT
    curl -X POST https://${aws_api_gateway_rest_api.api.id}.execute-api.${var.aws_region}.amazonaws.com/${aws_api_gateway_stage.dev.stage_name}/orders \
      -H 'Content-Type: application/json' \
      -d '{
        "customer_name": "John Doe",
        "product": "Widget",
        "quantity": 5,
        "price": 29.99
      }'
  EOT
}

