# 🚀 Get Started in 3 Steps

This guide will get you running in **under 5 minutes**!

---

## Step 1: Install Dependencies (2 minutes)

```bash
# Navigate to project
cd /Users/yanghe/Desktop/CS6650/6650-final-mastery/6650-final-mastery

# Install Python requirements
cd scripts
pip3 install -r requirements.txt

# Verify installations
python3 --version  # Should be 3.9+
terraform --version  # Should be 1.3+
docker --version  # Should be running
```

---

## Step 2: Deploy to LocalStack (2 minutes)

```bash
# Deploy infrastructure
./deploy_localstack.sh

# When prompted "Proceed with deployment? (y/n)", press: y
```

**Expected Output:**
```
✅ Deployment Successful!
API Endpoint: http://localhost:4566/restapis/.../dev/orders
Lambda Function: order-processor
DynamoDB Table: orders
S3 Bucket: order-receipts-localstack
```

**Copy your API endpoint** - you'll need it!

---

## Step 3: Test It! (1 minute)

```bash
# Quick test (replace YOUR_ENDPOINT with the one from Step 2)
python3 test_api.py --endpoint "YOUR_ENDPOINT"
```

**Expected Response:**
```
📤 Sending test order:
{
  "customer_name": "Test Customer",
  "product": "Test Widget",
  "quantity": 3,
  "price": 25.50
}

📥 Response:
  Status Code: 200
  ✅ Success!
  Order ID: 550e8400-e29b-41d4-a716-446655440000
  Total: $76.50
  Processing Time: 12.34ms
```

---

## 🎉 You're Running!

Your serverless order processing API is now live on LocalStack!

### What Just Happened?

1. ✅ LocalStack container started (Docker)
2. ✅ DynamoDB table created
3. ✅ S3 bucket created
4. ✅ Lambda function deployed
5. ✅ API Gateway endpoint configured
6. ✅ Test order processed successfully

---

## Next Steps

### Run a Load Test

```bash
# 100 requests, 10 concurrent
python3 load_test.py \
  --endpoint "YOUR_ENDPOINT" \
  --env localstack \
  --requests 100 \
  --concurrency 10 \
  --output ../results/localstack_test.json
```

### Deploy to AWS (Optional)

```bash
# Configure AWS credentials first
aws configure

# Deploy
./deploy_aws.sh
```

### Generate Comparison Charts

```bash
# After running tests on both LocalStack and AWS
python3 visualize.py \
  --localstack ../results/localstack_test_summary.json \
  --aws ../results/aws_test_summary.json \
  --output-dir ../visualizations

# View charts
open ../visualizations/latency_comparison.png
```

---

## 📚 Learn More

- **Detailed Guide**: See `QUICK_START.md`
- **Interview Prep**: See `PROJECT_SUMMARY.md`
- **Full Report**: See `report/Final_Report.md`
- **Architecture**: See `report/Architecture_Diagram.md`

---

## 🆘 Troubleshooting

### Error: "Connection refused to localhost:4566"

**Fix:** Start LocalStack manually
```bash
docker run -d --name localstack-final-mastery \
  -p 4566:4566 \
  -e SERVICES=lambda,dynamodb,s3,apigateway,iam \
  localstack/localstack
```

### Error: "Module not found"

**Fix:** Install Python requirements
```bash
cd scripts
pip3 install -r requirements.txt
```

### Error: "Terraform not found"

**Fix:** Install Terraform
```bash
# macOS
brew install terraform

# Or download from: https://www.terraform.io/downloads
```

---

## 🧹 Cleanup

When you're done:

```bash
./cleanup.sh
# Select option 1 (LocalStack only)
```

This removes all LocalStack resources and stops the Docker container.

---

## ✅ Success Checklist

- [ ] Python 3.9+ installed
- [ ] Terraform installed
- [ ] Docker running
- [ ] Dependencies installed (`pip3 install -r requirements.txt`)
- [ ] LocalStack deployed successfully
- [ ] API test passed
- [ ] Load test ran successfully

---

**Ready for more?** Check out `QUICK_START.md` for AWS deployment and advanced testing!

**Have questions?** Review `PROJECT_SUMMARY.md` for interview preparation tips!

