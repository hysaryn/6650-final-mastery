variable "table_name" {
  description = "Name of the DynamoDB table"
  type        = string
  default     = "orders"
}

variable "bucket_name" {
  description = "Name of the S3 bucket for receipts"
  type        = string
  default     = "order-receipts-localstack"
}

variable "function_name" {
  description = "Name of the Lambda function"
  type        = string
  default     = "order-processor"
}

