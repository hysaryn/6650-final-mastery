# Quick Start Guide

Get the LocalStack vs AWS comparison project running in 5 minutes!

## Prerequisites

- Docker (for LocalStack)
- Terraform >= 1.3.0
- Python 3.9+
- AWS CLI configured (for AWS deployment only)

## Option 1: LocalStack Deployment (Recommended for Testing)

### Step 1: Install Dependencies

```bash
# Install Python dependencies
cd scripts
pip3 install -r requirements.txt
```

### Step 2: Deploy to LocalStack

```bash
# Make scripts executable
chmod +x deploy_localstack.sh

# Run deployment
./deploy_localstack.sh
```

This will:
- Start LocalStack in Docker
- Deploy DynamoDB table, S3 bucket, Lambda function, and API Gateway
- Display your API endpoint

### Step 3: Test the API

```bash
# Copy the API endpoint from deployment output, then:
curl -X POST "YOUR_API_ENDPOINT_HERE" \
  -H 'Content-Type: application/json' \
  -d '{
    "customer_name": "John Doe",
    "product": "Widget Pro",
    "quantity": 5,
    "price": 29.99
  }'
```

Expected response:
```json
{
  "message": "Order processed successfully",
  "order_id": "uuid-here",
  "total": 149.95,
  "receipt_location": "s3://order-receipts-localstack/receipts/...",
  "processing_time_ms": 12.34
}
```

### Step 4: Run Load Tests

```bash
# Create results directory
mkdir -p ../results

# Run test
python3 load_test.py \
  --endpoint "YOUR_API_ENDPOINT" \
  --env localstack \
  --requests 100 \
  --concurrency 10 \
  --output ../results/localstack_test.json
```

---

## Option 2: AWS Deployment

**✅ Compatible with AWS Learner Lab!** This project uses the existing `LabRole` and works within Learner Lab's IAM restrictions.

### Step 1: Configure AWS Credentials

```bash
# If not already configured
aws configure
# Enter your Access Key ID, Secret Access Key, and region (us-west-2)
# For Learner Lab: Copy credentials from "AWS Details" → "AWS CLI"
```

### Step 2: Deploy to AWS

```bash
chmod +x deploy_aws.sh
./deploy_aws.sh
```

⚠️ **Note:** This creates AWS resources that may incur small charges (~$0.01 for testing)

### Step 3: Run Load Tests

```bash
python3 load_test.py \
  --endpoint "YOUR_AWS_API_ENDPOINT" \
  --env aws \
  --requests 100 \
  --concurrency 10 \
  --output ../results/aws_test.json
```

### Step 4: Collect CloudWatch Metrics (Optional)

```bash
python3 collect_metrics.py \
  --function-name order-processor \
  --table-name orders \
  --duration 30 \
  --output ../results/aws_metrics.json
```

---

## Generate Comparison Charts

Once you have results from both environments:

```bash
# Make sure you have both result files
ls ../results/localstack_test_summary.json
ls ../results/aws_test_summary.json

# Generate visualizations
python3 visualize.py \
  --localstack ../results/localstack_test_summary.json \
  --aws ../results/aws_test_summary.json \
  --output-dir ../visualizations
```

This creates:
- `latency_comparison.png` - Bar charts comparing key metrics
- `latency_distribution_cdf.png` - CDF plot showing latency distributions
- `summary_table.png` - Formatted comparison table

---

## Complete Experiment Workflow

Run the full comparison analysis:

```bash
# 1. Deploy both environments
./deploy_localstack.sh
./deploy_aws.sh

# 2. Run identical load tests
python3 load_test.py --endpoint "LOCALSTACK_ENDPOINT" --env localstack --requests 500 --concurrency 25 --output ../results/ls_500.json
python3 load_test.py --endpoint "AWS_ENDPOINT" --env aws --requests 500 --concurrency 25 --output ../results/aws_500.json

# 3. Generate visualizations
python3 visualize.py \
  --localstack ../results/ls_500_summary.json \
  --aws ../results/aws_500_summary.json \
  --output-dir ../visualizations

# 4. View results
open ../visualizations/latency_comparison.png
open ../report/Final_Report.md
```

---

## Cleanup

When you're done testing:

```bash
# Interactive cleanup menu
chmod +x cleanup.sh
./cleanup.sh

# Or manually:
# LocalStack: docker stop localstack-final-mastery
# AWS: cd ../terraform/aws && terraform destroy
```

---

## Common Issues

### Issue: "Connection refused to localhost:4566"

**Solution:** LocalStack container not running. Start it:
```bash
docker run -d --name localstack-final-mastery -p 4566:4566 localstack/localstack
```

### Issue: "Module not found" errors in Python

**Solution:** Install requirements:
```bash
pip3 install -r scripts/requirements.txt
```

### Issue: Terraform state errors

**Solution:** Clear state and redeploy:
```bash
cd terraform/localstack  # or terraform/aws
rm -rf .terraform terraform.tfstate*
terraform init
```

### Issue: AWS deployment fails with "InvalidClientTokenId"

**Solution:** Check AWS credentials:
```bash
aws sts get-caller-identity
# If this fails, run: aws configure
```

---

## Next Steps

1. **Read the full report:** `report/Final_Report.md`
2. **Experiment with different load patterns:**
   - High concurrency: `--requests 1000 --concurrency 100`
   - Sustained load: `--requests 500 --rps 50`
   - Burst traffic: `--requests 1000 --concurrency 200`
3. **Analyze cold start behavior:**
   - Wait 10 minutes, then send a single request
   - Measure the first request latency vs subsequent requests
4. **Modify the Lambda function:**
   - Add artificial delays
   - Implement caching
   - Test error handling

---

## Support

For questions or issues:
- Review the main README.md
- Check the full report in `report/Final_Report.md`
- Examine Terraform configurations in `terraform/`

**Project Repository:** [Add your GitHub URL]  
**Author:** Yang He  
**Course:** CS6650 - Northeastern University

