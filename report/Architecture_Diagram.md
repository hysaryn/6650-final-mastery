# Architecture Diagrams

## 1. High-Level System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Load Testing Client                       │
│                       (Python Load Tester)                       │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ HTTP POST /orders
                             │ (JSON payload)
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                       API Gateway (REST)                         │
│  • Request routing & throttling                                 │
│  • API key management (optional)                                │
│  • CORS handling                                                │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ Lambda Invocation
                             │ (Event payload)
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│              Lambda Function (Python 3.9)                        │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  1. Validate order data (customer, product, qty, price) │   │
│  │  2. Generate order ID (UUID)                            │   │
│  │  3. Calculate total                                     │   │
│  │  4. Store order in DynamoDB ───────────────────┐        │   │
│  │  5. Create receipt                             │        │   │
│  │  6. Archive to S3 ─────────────────┐           │        │   │
│  │  7. Return response with metrics   │           │        │   │
│  └────────────────────────────────────┼───────────┼────────┘   │
│                                        │           │            │
│  Environment: 128MB RAM, 30s timeout   │           │            │
│  Runtime: boto3 for AWS SDK            │           │            │
└────────────────────────────────────────┼───────────┼────────────┘
                                         │           │
                    ┌────────────────────┘           └────────────────┐
                    ▼                                                 ▼
    ┌───────────────────────────┐                   ┌────────────────────────┐
    │      DynamoDB Table        │                   │      S3 Bucket         │
    │       (orders)             │                   │   (order-receipts)     │
    ├───────────────────────────┤                   ├────────────────────────┤
    │ Partition Key: order_id   │                   │ Path Structure:        │
    │ Attributes:                │                   │   receipts/YYYY-MM-DD/ │
    │  • customer_name           │                   │     {order_id}.json    │
    │  • product                 │                   │                        │
    │  • quantity                │                   │ Features:              │
    │  • price                   │                   │  • Versioning enabled  │
    │  • total                   │                   │  • Encryption at rest  │
    │  • timestamp               │                   │  • JSON content type   │
    │  • status                  │                   │                        │
    │                            │                   │                        │
    │ Billing: PAY_PER_REQUEST   │                   │                        │
    └───────────────────────────┘                   └────────────────────────┘
```

## 2. Deployment Comparison: LocalStack vs AWS

### LocalStack Deployment

```
┌─────────────────────────────────────────────────────────────────┐
│                    Developer Machine (localhost)                 │
│                                                                  │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │              Docker Container: LocalStack                   │ │
│  │                                                             │ │
│  │  Port 4566 (Unified Endpoint)                              │ │
│  │  ┌─────────────────────────────────────────────────────┐   │ │
│  │  │ Emulated AWS Services                               │   │ │
│  │  │                                                      │   │ │
│  │  │  • Lambda Runtime (local execution)                 │   │ │
│  │  │  • DynamoDB (in-memory or persistent)               │   │ │
│  │  │  • S3 (file system backed)                          │   │ │
│  │  │  • API Gateway (mock router)                        │   │ │
│  │  │  • IAM (mock auth)                                  │   │ │
│  │  │                                                      │   │ │
│  │  │  Characteristics:                                    │   │ │
│  │  │  ✓ Instant deployment (<1 minute)                   │   │ │
│  │  │  ✓ No network latency                               │   │ │
│  │  │  ✓ Zero AWS costs                                   │   │ │
│  │  │  ✓ Offline capable                                  │   │ │
│  │  │  ✗ Limited AWS feature parity                       │   │ │
│  │  └──────────────────────────────────────────────────────┘   │ │
│  └────────────────────────────────────────────────────────────┘ │
│                                                                  │
│  Terraform Provider Config:                                     │
│    endpoints {                                                  │
│      lambda     = "http://localhost:4566"                       │
│      dynamodb   = "http://localhost:4566"                       │
│      s3         = "http://localhost:4566"                       │
│    }                                                            │
└─────────────────────────────────────────────────────────────────┘
```

### AWS Cloud Deployment

```
┌─────────────────────────────────────────────────────────────────┐
│                      AWS Cloud (us-west-2)                       │
│                                                                  │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │                  Availability Zone 1a                       │ │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │ │
│  │  │   Lambda     │  │  DynamoDB    │  │      S3      │     │ │
│  │  │   Instance   │  │   Partition  │  │   Regional   │     │ │
│  │  └──────────────┘  └──────────────┘  └──────────────┘     │ │
│  └────────────────────────────────────────────────────────────┘ │
│                                                                  │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │                  Availability Zone 1b                       │ │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │ │
│  │  │   Lambda     │  │  DynamoDB    │  │      S3      │     │ │
│  │  │   Instance   │  │   Partition  │  │  Replication │     │ │
│  │  └──────────────┘  └──────────────┘  └──────────────┘     │ │
│  └────────────────────────────────────────────────────────────┘ │
│                                                                  │
│  Regional Services:                                             │
│  ┌─────────────────────┐  ┌─────────────────────┐              │
│  │   API Gateway       │  │   CloudWatch        │              │
│  │   (Edge-optimized)  │  │   (Logs & Metrics)  │              │
│  └─────────────────────┘  └─────────────────────┘              │
│                                                                  │
│  Characteristics:                                               │
│    ✓ High availability (99.99% SLA)                            │
│    ✓ Auto-scaling to thousands of req/s                        │
│    ✓ Global CDN and edge locations                             │
│    ✓ Managed security and compliance                           │
│    ✓ Full AWS feature set                                      │
│    ✗ Network latency (50-200ms typical)                        │
│    ✗ Cold start delays (300-800ms)                             │
│    ✗ Costs scale with usage                                    │
└─────────────────────────────────────────────────────────────────┘
```

## 3. Request Flow Sequence Diagram

```
Client          API Gateway        Lambda           DynamoDB         S3
  │                  │                │                │              │
  │ POST /orders     │                │                │              │
  ├─────────────────>│                │                │              │
  │                  │                │                │              │
  │                  │ Invoke Lambda  │                │              │
  │                  ├───────────────>│                │              │
  │                  │                │                │              │
  │                  │                │ Validate data  │              │
  │                  │                │ Generate UUID  │              │
  │                  │                │                │              │
  │                  │                │ PutItem        │              │
  │                  │                ├───────────────>│              │
  │                  │                │                │              │
  │                  │                │ <ACK>          │              │
  │                  │                │<───────────────┤              │
  │                  │                │                │              │
  │                  │                │ Create receipt │              │
  │                  │                │ (JSON)         │              │
  │                  │                │                │              │
  │                  │                │ PutObject                     │
  │                  │                ├──────────────────────────────>│
  │                  │                │                               │
  │                  │                │            <ACK>              │
  │                  │                │<──────────────────────────────┤
  │                  │                │                               │
  │                  │ Response       │                               │
  │                  │ (order_id,     │                               │
  │                  │  total, etc)   │                               │
  │                  │<───────────────┤                               │
  │                  │                │                               │
  │ 200 OK           │                │                               │
  │ (JSON response)  │                │                               │
  │<─────────────────┤                │                               │
  │                  │                │                               │
```

## 4. Data Model

### DynamoDB Schema

```
Table: orders
┌─────────────────────────────────────────────────────────────┐
│ order_id (Partition Key - String)                           │
├─────────────────────────────────────────────────────────────┤
│ customer_name     │ String  │ "John Doe"                    │
│ product           │ String  │ "Widget Pro"                  │
│ quantity          │ Number  │ 5                             │
│ price             │ Number  │ 29.99                         │
│ total             │ Number  │ 149.95                        │
│ timestamp         │ String  │ "2024-12-01T10:30:00Z"        │
│ status            │ String  │ "processed"                   │
└─────────────────────────────────────────────────────────────┘

Access Pattern: Get by order_id (single-item lookup)
Indexes: None (simple key-value store)
```

### S3 Object Structure

```
Bucket: order-receipts-{env}
└── receipts/
    ├── 2024-12-01/
    │   ├── {uuid-1}.json
    │   ├── {uuid-2}.json
    │   └── {uuid-3}.json
    ├── 2024-12-02/
    │   └── {uuid-4}.json
    └── ...

Receipt JSON Format:
{
  "receipt_id": "uuid",
  "date": "2024-12-01T10:30:00Z",
  "customer": "John Doe",
  "items": [
    {
      "product": "Widget Pro",
      "quantity": 5,
      "unit_price": 29.99,
      "subtotal": 149.95
    }
  ],
  "total": 149.95,
  "status": "processed",
  "thank_you_message": "Thank you for your order!"
}
```

## 5. Metrics Collection Architecture

```
                    ┌──────────────────────────────────────┐
                    │         Lambda Function              │
                    │  (Automatic CloudWatch integration)  │
                    └─────────────────┬────────────────────┘
                                      │
                                      │ Metrics Stream
                                      ▼
                    ┌──────────────────────────────────────┐
                    │         CloudWatch                   │
                    │                                      │
                    │  Metrics:                            │
                    │   • Invocations (count)              │
                    │   • Duration (ms)                    │
                    │   • Errors (count)                   │
                    │   • Throttles (count)                │
                    │   • ConcurrentExecutions (count)     │
                    │                                      │
                    │  Logs:                               │
                    │   • Function execution logs          │
                    │   • Error traces                     │
                    └─────────────────┬────────────────────┘
                                      │
                                      │ GetMetricStatistics API
                                      ▼
                    ┌──────────────────────────────────────┐
                    │    collect_metrics.py                │
                    │  (Python boto3 script)               │
                    │                                      │
                    │  • Query CloudWatch API              │
                    │  • Aggregate datapoints              │
                    │  • Export to JSON                    │
                    └─────────────────┬────────────────────┘
                                      │
                                      │ JSON Output
                                      ▼
                    ┌──────────────────────────────────────┐
                    │      visualize.py                    │
                    │  (matplotlib/numpy)                  │
                    │                                      │
                    │  Generates:                          │
                    │   • Latency comparison charts        │
                    │   • CDF plots                        │
                    │   • Summary tables                   │
                    └──────────────────────────────────────┘
```

## 6. Infrastructure as Code Structure

```
terraform/
├── localstack/
│   ├── main.tf              # Resource definitions
│   │   ├─ provider (LocalStack endpoints)
│   │   ├─ aws_dynamodb_table
│   │   ├─ aws_s3_bucket
│   │   ├─ aws_iam_role
│   │   ├─ aws_lambda_function
│   │   └─ aws_api_gateway_rest_api
│   │
│   ├── variables.tf         # Input variables
│   │   ├─ table_name
│   │   ├─ bucket_name
│   │   └─ function_name
│   │
│   └── outputs.tf           # Output values
│       ├─ api_endpoint
│       ├─ lambda_function_name
│       └─ test_command
│
└── aws/
    ├── main.tf              # Resource definitions (identical logic)
    │   ├─ provider (standard AWS)
    │   ├─ aws_dynamodb_table
    │   ├─ aws_s3_bucket (+ versioning, encryption)
    │   ├─ aws_iam_role
    │   ├─ aws_lambda_function
    │   ├─ aws_api_gateway_rest_api
    │   └─ aws_cloudwatch_log_group
    │
    ├── variables.tf         # Input variables (same schema)
    └── outputs.tf           # Output values (same schema)
```

---

## Key Design Decisions

1. **Serverless Architecture**: Chosen for scalability and cost-efficiency
2. **Identical Infrastructure**: Same Terraform code enables fair comparison
3. **Simple Data Model**: Single table design for clarity
4. **JSON-based Communication**: Industry standard, easy to debug
5. **Pay-per-request DynamoDB**: No capacity planning needed
6. **Separate receipt storage**: S3 for long-term archival separate from operational data

---

**Last Updated:** December 2024  
**Author:** Yang He

