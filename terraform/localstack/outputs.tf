output "api_endpoint" {
  description = "API Gateway endpoint URL"
  value       = "http://localhost:4566/restapis/${aws_api_gateway_rest_api.api.id}/${aws_api_gateway_stage.dev.stage_name}/_user_request_/orders"
}

output "lambda_function_name" {
  description = "Lambda function name"
  value       = aws_lambda_function.order_processor.function_name
}

output "dynamodb_table_name" {
  description = "DynamoDB table name"
  value       = aws_dynamodb_table.orders.name
}

output "s3_bucket_name" {
  description = "S3 bucket name"
  value       = aws_s3_bucket.receipts.id
}

output "test_command" {
  description = "Example curl command to test the API"
  value       = <<-EOT
    curl -X POST http://localhost:4566/restapis/${aws_api_gateway_rest_api.api.id}/${aws_api_gateway_stage.dev.stage_name}/_user_request_/orders \
      -H 'Content-Type: application/json' \
      -d '{
        "customer_name": "John Doe",
        "product": "Widget",
        "quantity": 5,
        "price": 29.99
      }'
  EOT
}

