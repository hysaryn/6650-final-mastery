#!/bin/bash
# Deploy to LocalStack
# This script starts LocalStack and deploys the infrastructure

set -e

echo "========================================"
echo "LocalStack Deployment Script"
echo "========================================"

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Error: Docker is not running. Please start Docker first."
    exit 1
fi

# Check if LocalStack is already running
if docker ps | grep -q localstack; then
    echo "✅ LocalStack container is already running"
else
    echo "🚀 Starting LocalStack container..."
    docker run -d \
        --name localstack-final-mastery \
        --rm \
        -p 4566:4566 \
        -p 4571:4571 \
        -e SERVICES=lambda,dynamodb,s3,apigateway,iam \
        -e DEBUG=1 \
        -e LAMBDA_EXECUTOR=local \
        localstack/localstack:latest
    
    echo "⏳ Waiting for LocalStack to be ready..."
    sleep 10
fi

# Check LocalStack health
echo "🔍 Checking LocalStack health..."
curl -s http://localhost:4566/_localstack/health | python3 -m json.tool || echo "Warning: Health check failed, continuing anyway..."

# Navigate to terraform directory
cd ../terraform/localstack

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
    API_ENDPOINT=$(terraform output -raw api_endpoint 2>/dev/null || echo "http://localhost:4566/restapis/...")
    
    echo "📊 Deployment Details:"
    echo "  API Endpoint: $API_ENDPOINT"
    echo "  Lambda Function: $(terraform output -raw lambda_function_name 2>/dev/null || echo "order-processor")"
    echo "  DynamoDB Table: $(terraform output -raw dynamodb_table_name 2>/dev/null || echo "orders")"
    echo "  S3 Bucket: $(terraform output -raw s3_bucket_name 2>/dev/null || echo "order-receipts-localstack")"
    echo ""
    
    echo "🧪 Test the API with:"
    echo "curl -X POST $API_ENDPOINT \\"
    echo "  -H 'Content-Type: application/json' \\"
    echo "  -d '{\"customer_name\":\"John Doe\",\"product\":\"Widget\",\"quantity\":5,\"price\":29.99}'"
    echo ""
    
    echo "📈 Run load tests with:"
    echo "cd ../../scripts"
    echo "python3 load_test.py --endpoint $API_ENDPOINT --env localstack --requests 100 --concurrency 10"
    echo ""
else
    echo "❌ Deployment cancelled"
    exit 1
fi

