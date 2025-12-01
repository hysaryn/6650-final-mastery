#!/bin/bash
# Deploy to AWS
# This script deploys the infrastructure to AWS

set -e

echo "========================================"
echo "AWS Deployment Script"
echo "========================================"

# Check if AWS CLI is installed
if ! command -v aws &> /dev/null; then
    echo "❌ Error: AWS CLI is not installed"
    exit 1
fi

# Check AWS credentials
echo "🔍 Checking AWS credentials..."
if ! aws sts get-caller-identity &> /dev/null; then
    echo "❌ Error: AWS credentials not configured"
    echo "Please run: aws configure"
    exit 1
fi

ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
echo "✅ Authenticated as AWS Account: $ACCOUNT_ID"

# Navigate to terraform directory
cd ../terraform/aws

# Check if Terraform is installed
if ! command -v terraform &> /dev/null; then
    echo "❌ Error: Terraform is not installed"
    exit 1
fi

echo ""
echo "🏗️  Deploying infrastructure with Terraform..."
terraform init

echo ""
echo "📋 Terraform plan:"
terraform plan

echo ""
echo "⚠️  WARNING: This will create AWS resources that may incur charges!"
read -p "Proceed with deployment? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]
then
    terraform apply -auto-approve
    
    echo ""
    echo "========================================"
    echo "✅ Deployment Successful!"
    echo "========================================"
    echo ""
    
    # Get outputs
    API_ENDPOINT=$(terraform output -raw api_endpoint)
    LAMBDA_NAME=$(terraform output -raw lambda_function_name)
    TABLE_NAME=$(terraform output -raw dynamodb_table_name)
    BUCKET_NAME=$(terraform output -raw s3_bucket_name)
    
    echo "📊 Deployment Details:"
    echo "  API Endpoint: $API_ENDPOINT"
    echo "  Lambda Function: $LAMBDA_NAME"
    echo "  DynamoDB Table: $TABLE_NAME"
    echo "  S3 Bucket: $BUCKET_NAME"
    echo ""
    
    echo "🧪 Test the API with:"
    echo "curl -X POST $API_ENDPOINT \\"
    echo "  -H 'Content-Type: application/json' \\"
    echo "  -d '{\"customer_name\":\"John Doe\",\"product\":\"Widget\",\"quantity\":5,\"price\":29.99}'"
    echo ""
    
    echo "📈 Run load tests with:"
    echo "cd ../../scripts"
    echo "python3 load_test.py --endpoint $API_ENDPOINT --env aws --requests 100 --concurrency 10"
    echo ""
    
    echo "📊 Collect CloudWatch metrics with:"
    echo "python3 collect_metrics.py --function-name $LAMBDA_NAME --table-name $TABLE_NAME --duration 60 --output ../results/aws_metrics.json"
    echo ""
    
    echo "💰 Estimated Monthly Cost:"
    echo "  ~\$8-10 for 1M requests (see report for breakdown)"
    echo ""
    
    echo "🧹 To destroy resources when done:"
    echo "cd ../terraform/aws && terraform destroy"
    echo ""
else
    echo "❌ Deployment cancelled"
    exit 1
fi

