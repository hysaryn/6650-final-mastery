#!/usr/bin/env python3
"""
Simple API Test Script
Quick validation that the API is working
"""

import requests
import json
import sys
import argparse

def test_api(endpoint):
    """Send a test order request"""
    print(f"\n{'='*60}")
    print(f"Testing API Endpoint")
    print(f"{'='*60}")
    print(f"Endpoint: {endpoint}\n")
    
    # Test order
    order = {
        "customer_name": "Test Customer",
        "product": "Test Widget",
        "quantity": 3,
        "price": 25.50
    }
    
    print(f"📤 Sending test order:")
    print(json.dumps(order, indent=2))
    
    try:
        response = requests.post(
            endpoint,
            json=order,
            timeout=10,
            headers={'Content-Type': 'application/json'}
        )
        
        print(f"\n📥 Response:")
        print(f"  Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"  ✅ Success!")
            print(f"  Order ID: {data.get('order_id')}")
            print(f"  Total: ${data.get('total'):.2f}")
            print(f"  Processing Time: {data.get('processing_time_ms')}ms")
            print(f"  Receipt: {data.get('receipt_location')}")
            return True
        else:
            print(f"  ❌ Error!")
            print(f"  Response: {response.text}")
            return False
            
    except requests.exceptions.Timeout:
        print(f"\n❌ Request timed out")
        return False
    except requests.exceptions.ConnectionError:
        print(f"\n❌ Connection error - is the service running?")
        return False
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        return False
    finally:
        print(f"\n{'='*60}\n")

def main():
    parser = argparse.ArgumentParser(description='Test the order API')
    parser.add_argument('--endpoint', required=True, help='API endpoint URL')
    
    args = parser.parse_args()
    
    success = test_api(args.endpoint)
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()

