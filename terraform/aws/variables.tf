variable "aws_region" {
  description = "AWS region for deployment"
  type        = string
  default     = "us-west-2"
}

variable "table_name" {
  description = "Name of the DynamoDB table"
  type        = string
  default     = "orders"
}

variable "bucket_name" {
  description = "Prefix for the S3 bucket name (will be made unique)"
  type        = string
  default     = "order-receipts-aws"
}

variable "function_name" {
  description = "Name of the Lambda function"
  type        = string
  default     = "order-processor"
}

