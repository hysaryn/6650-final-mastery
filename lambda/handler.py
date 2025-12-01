"""
Order Processing Lambda Function
Handles incoming orders, stores in DynamoDB, and archives receipts to S3
Designed to run on both LocalStack and AWS for comparison analysis
"""

import json
import os
import time
import uuid
from datetime import datetime
from decimal import Decimal
import boto3
from botocore.exceptions import ClientError

# Initialize AWS clients
dynamodb = boto3.resource('dynamodb')
s3 = boto3.client('s3')

# Environment variables
TABLE_NAME = os.environ.get('TABLE_NAME', 'orders')
BUCKET_NAME = os.environ.get('BUCKET_NAME', 'order-receipts')

def lambda_handler(event, context):
    """
    Main Lambda handler for processing orders
    
    Args:
        event: API Gateway event with order data
        context: Lambda context
        
    Returns:
        API Gateway response with status and order details
    """
    start_time = time.time()
    
    try:
        # Parse request body
        if isinstance(event.get('body'), str):
            body = json.loads(event['body'])
        else:
            body = event.get('body', {})
        
        # Validate required fields
        validation_error = validate_order(body)
        if validation_error:
            return create_response(400, {'error': validation_error})
        
        # Generate order ID and timestamp
        order_id = str(uuid.uuid4())
        timestamp = datetime.utcnow().isoformat()
        
        # Create order object
        order = {
            'order_id': order_id,
            'customer_name': body['customer_name'],
            'product': body['product'],
            'quantity': int(body['quantity']),
            'price': Decimal(str(body['price'])),
            'total': Decimal(str(body['quantity'])) * Decimal(str(body['price'])),
            'timestamp': timestamp,
            'status': 'processed'
        }
        
        # Store in DynamoDB
        table = dynamodb.Table(TABLE_NAME)
        table.put_item(Item=order)
        
        # Archive receipt to S3
        receipt = create_receipt(order)
        s3_key = f"receipts/{timestamp[:10]}/{order_id}.json"
        
        s3.put_object(
            Bucket=BUCKET_NAME,
            Key=s3_key,
            Body=json.dumps(receipt, default=decimal_default),
            ContentType='application/json'
        )
        
        # Calculate processing time
        processing_time = (time.time() - start_time) * 1000  # Convert to ms
        
        # Return success response
        return create_response(200, {
            'message': 'Order processed successfully',
            'order_id': order_id,
            'total': float(order['total']),
            'receipt_location': f's3://{BUCKET_NAME}/{s3_key}',
            'processing_time_ms': round(processing_time, 2)
        })
        
    except ClientError as e:
        print(f"AWS Error: {e}")
        return create_response(500, {
            'error': 'Database error',
            'details': str(e)
        })
    except Exception as e:
        print(f"Unexpected error: {e}")
        return create_response(500, {
            'error': 'Internal server error',
            'details': str(e)
        })

def validate_order(body):
    """
    Validate order data
    
    Args:
        body: Request body dictionary
        
    Returns:
        Error message string or None if valid
    """
    required_fields = ['customer_name', 'product', 'quantity', 'price']
    
    for field in required_fields:
        if field not in body:
            return f"Missing required field: {field}"
    
    # Validate quantity
    try:
        quantity = int(body['quantity'])
        if quantity <= 0:
            return "Quantity must be positive"
        if quantity > 1000:
            return "Quantity exceeds maximum (1000)"
    except (ValueError, TypeError):
        return "Invalid quantity format"
    
    # Validate price
    try:
        price = float(body['price'])
        if price <= 0:
            return "Price must be positive"
        if price > 1000000:
            return "Price exceeds maximum"
    except (ValueError, TypeError):
        return "Invalid price format"
    
    # Validate customer name
    if not isinstance(body['customer_name'], str) or len(body['customer_name']) < 2:
        return "Customer name must be at least 2 characters"
    
    # Validate product
    if not isinstance(body['product'], str) or len(body['product']) < 2:
        return "Product name must be at least 2 characters"
    
    return None

def create_receipt(order):
    """
    Create a formatted receipt from order data
    
    Args:
        order: Order dictionary
        
    Returns:
        Receipt dictionary
    """
    return {
        'receipt_id': order['order_id'],
        'date': order['timestamp'],
        'customer': order['customer_name'],
        'items': [
            {
                'product': order['product'],
                'quantity': order['quantity'],
                'unit_price': float(order['price']),
                'subtotal': float(order['total'])
            }
        ],
        'total': float(order['total']),
        'status': order['status'],
        'thank_you_message': 'Thank you for your order!'
    }

def create_response(status_code, body):
    """
    Create API Gateway response
    
    Args:
        status_code: HTTP status code
        body: Response body dictionary
        
    Returns:
        API Gateway formatted response
    """
    return {
        'statusCode': status_code,
        'headers': {
            'Content-Type': 'application/json',
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Headers': 'Content-Type',
            'Access-Control-Allow-Methods': 'POST, GET, OPTIONS'
        },
        'body': json.dumps(body, default=decimal_default)
    }

def decimal_default(obj):
    """Helper function to serialize Decimal objects to float for JSON"""
    if isinstance(obj, Decimal):
        return float(obj)
    raise TypeError(f"Object of type {type(obj)} is not JSON serializable")

# For local testing
if __name__ == "__main__":
    # Mock event
    test_event = {
        'body': json.dumps({
            'customer_name': 'John Doe',
            'product': 'Widget Pro',
            'quantity': 5,
            'price': 29.99
        })
    }
    
    # Mock context
    class MockContext:
        def __init__(self):
            self.function_name = "test-function"
            self.memory_limit_in_mb = 128
            self.invoked_function_arn = "arn:aws:lambda:us-west-2:123456789012:function:test"
            self.aws_request_id = str(uuid.uuid4())
    
    print("Testing Lambda function locally...")
    response = lambda_handler(test_event, MockContext())
    print(json.dumps(response, indent=2))

