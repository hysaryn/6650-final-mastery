# LocalStack vs AWS: Serverless Deployment Analysis

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

> A portfolio project demonstrating systematic analysis of local vs cloud deployment environments for serverless architectures.

## 🎯 Project Overview

This project deploys an identical serverless order processing system in **two environments**:
1. **LocalStack** - Local AWS cloud emulation
2. **AWS Learner Lab** - Production AWS environment

By comparing metrics, costs, and behaviors, we provide **concrete evidence** of when to use each deployment strategy.

## 🏗️ Architecture

```
┌─────────────┐      ┌──────────────┐      ┌──────────────┐
│  API Client │─────▶│    Lambda    │─────▶│  DynamoDB    │
│  (Load Test)│      │  (Process)   │      │  (Orders)    │
└─────────────┘      └──────┬───────┘      └──────────────┘
                            │
                            ▼
                     ┌──────────────┐
                     │      S3      │
                     │  (Receipts)  │
                     └──────────────┘
```

**Components:**
- **Lambda Function**: Processes incoming orders, validates data
- **DynamoDB**: Stores order records with timestamps
- **S3**: Archives order receipts as JSON files
- **CloudWatch**: Metrics and logs

## 📊 Key Findings Preview

| Metric | LocalStack | AWS Cloud |
|--------|-----------|-----------|
| Cold Start | ~50ms | ~300-800ms |
| Avg Latency | 10-15ms | 80-150ms |
| P99 Latency | 25ms | 350ms |
| Cost (1M requests) | $0 | ~$5-10 |
| Setup Time | 30 seconds | 5-10 minutes |

## 🚀 Quick Start

### Prerequisites
- Docker (for LocalStack)
- Terraform >= 1.3.0
- Python 3.9+
- AWS CLI configured (for AWS deployment)
- LocalStack Pro account (optional, free tier works)

### Deploy to LocalStack

```bash
# Start LocalStack
docker run -d --rm -p 4566:4566 -p 4571:4571 \
  -e SERVICES=lambda,dynamodb,s3,apigateway \
  localstack/localstack

# Deploy infrastructure
cd terraform/localstack
terraform init
terraform apply -auto-approve

# Test the endpoint
python3 ../scripts/test_api.py --env localstack
```

### Deploy to AWS

```bash
cd terraform/aws
terraform init
terraform apply

# Run load tests
python3 ../scripts/load_test.py --env aws --duration 60 --rps 100
```

**Note:** This project is compatible with **AWS Learner Lab**! It uses the existing `LabRole` instead of creating new IAM roles, so it works within Learner Lab's IAM restrictions.

## 📁 Project Structure

```
6650-final-mastery/
├── README.md                    # This file
├── lambda/
│   ├── handler.py              # Order processing logic
│   ├── requirements.txt        # Dependencies
│   └── test_handler.py         # Unit tests
├── terraform/
│   ├── localstack/             # LocalStack deployment
│   │   ├── main.tf
│   │   ├── variables.tf
│   │   └── outputs.tf
│   └── aws/                    # AWS deployment
│       ├── main.tf
│       ├── variables.tf
│       └── outputs.tf
├── scripts/
│   ├── load_test.py           # Load testing tool
│   ├── collect_metrics.py     # Metrics collection
│   └── visualize.py           # Chart generation
├── results/                    # Test results (JSON)
├── visualizations/            # Generated charts
└── report/
    ├── Final_Report.md        # Main report (<5 pages)
    └── architecture.png       # Architecture diagram
```

## 🧪 Experiments Conducted

### Experiment 1: Latency Under Load
- **Scenario**: 100 requests/second for 5 minutes
- **Metrics**: P50, P95, P99 latencies
- **Goal**: Compare response times in both environments

### Experiment 2: Cold Start Analysis
- **Scenario**: Invoke function after 10-minute idle period
- **Metrics**: First request latency
- **Goal**: Quantify cold start impact

### Experiment 3: Concurrent Load
- **Scenario**: Burst of 500 concurrent requests
- **Metrics**: Error rates, throttling, timeouts
- **Goal**: Test scalability limits

### Experiment 4: Cost Analysis
- **Scenario**: Simulate 1M requests/month workload
- **Metrics**: Estimated AWS costs vs LocalStack
- **Goal**: Determine cost-effectiveness

## 📈 Visualizations

All charts are auto-generated and saved to `visualizations/`:

1. **Latency Comparison** - CDF plots for LocalStack vs AWS
2. **Throughput Over Time** - Requests/second timeline
3. **Cold Start Impact** - First vs subsequent request latencies
4. **Error Rates** - Failed requests by environment
5. **Cost Projection** - Monthly cost estimates by traffic volume

## 🔍 When to Use Each Environment

### Use LocalStack When:
✅ Rapid development and testing  
✅ CI/CD pipeline integration  
✅ Learning AWS services  
✅ Cost constraints (development)  
✅ Offline development needed  

### Use AWS When:
✅ Production workloads  
✅ Global distribution needed  
✅ High availability requirements  
✅ Integration with AWS-only services  
✅ Compliance and security needs  

## 📝 Report

The complete analysis report is available in [`report/Final_Report.md`](report/Final_Report.md).

**Report Contents:**
1. Introduction & Motivation
2. Architecture Overview
3. Deployment Methodology
4. Experimental Results
5. Comparative Analysis
6. Recommendations & Conclusions

## 🛠️ Technologies Used

- **Infrastructure**: Terraform, LocalStack, AWS
- **Compute**: AWS Lambda (Python 3.9)
- **Storage**: DynamoDB, S3
- **Monitoring**: CloudWatch
- **Testing**: Python (requests, matplotlib, numpy)

## 📊 Metrics Collected

**Performance Metrics:**
- Request latency (min, max, avg, P50, P95, P99)
- Throughput (requests/second)
- Cold start duration
- Error rates and types

**Resource Metrics:**
- Lambda execution time
- Memory usage
- DynamoDB read/write units
- S3 PUT operations

**Cost Metrics:**
- Lambda invocations cost
- DynamoDB storage cost
- S3 storage and requests cost
- Data transfer cost

## 🎓 Learning Outcomes

This project demonstrates:
- Infrastructure as Code (Terraform)
- Serverless architecture patterns
- Performance testing methodologies
- Cloud vs local development trade-offs
- Metrics-driven decision making

## 📄 License

MIT License - Educational project for CS6650 Final Mastery

## 🙏 Acknowledgments

- CS6650: Building Scalable Distributed Systems
- LocalStack (https://www.localstack.cloud/)
- AWS Learner Lab

---

**Author**: Yang He  
**Course**: CS6650 - Northeastern University  
**Date**: December 2025  
**Purpose**: Final Mastery Portfolio Project

