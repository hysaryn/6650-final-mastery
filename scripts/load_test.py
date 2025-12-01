#!/usr/bin/env python3
"""
Load Testing Script for Order Processing API
Supports both LocalStack and AWS deployments
Collects detailed latency metrics for comparison
"""

import argparse
import json
import time
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
import statistics
import random

class LoadTester:
    def __init__(self, endpoint_url, env_name):
        self.endpoint_url = endpoint_url
        self.env_name = env_name
        self.results = []
        
    def generate_order(self):
        """Generate a random test order"""
        products = ['Widget', 'Gadget', 'Tool', 'Device', 'Component']
        names = ['John Doe', 'Jane Smith', 'Bob Johnson', 'Alice Williams', 'Charlie Brown']
        
        return {
            'customer_name': random.choice(names),
            'product': random.choice(products),
            'quantity': random.randint(1, 10),
            'price': round(random.uniform(10.0, 100.0), 2)
        }
    
    def send_request(self, request_id):
        """Send a single order request and measure latency"""
        order = self.generate_order()
        
        start_time = time.time()
        try:
            response = requests.post(
                self.endpoint_url,
                json=order,
                timeout=30,
                headers={'Content-Type': 'application/json'}
            )
            latency = (time.time() - start_time) * 1000  # Convert to ms
            
            success = response.status_code == 200
            
            result = {
                'request_id': request_id,
                'timestamp': datetime.utcnow().isoformat(),
                'latency_ms': latency,
                'status_code': response.status_code,
                'success': success,
                'error': None if success else response.text
            }
            
            # Try to extract processing time from response
            if success:
                try:
                    response_data = response.json()
                    result['server_processing_ms'] = response_data.get('processing_time_ms', None)
                except:
                    pass
            
            return result
            
        except requests.exceptions.Timeout:
            latency = (time.time() - start_time) * 1000
            return {
                'request_id': request_id,
                'timestamp': datetime.utcnow().isoformat(),
                'latency_ms': latency,
                'status_code': 0,
                'success': False,
                'error': 'Timeout'
            }
        except Exception as e:
            latency = (time.time() - start_time) * 1000
            return {
                'request_id': request_id,
                'timestamp': datetime.utcnow().isoformat(),
                'latency_ms': latency,
                'status_code': 0,
                'success': False,
                'error': str(e)
            }
    
    def run_load_test(self, total_requests, concurrency, rps=None):
        """
        Run load test with specified parameters
        
        Args:
            total_requests: Total number of requests to send
            concurrency: Number of concurrent threads
            rps: Requests per second (None for unlimited)
        """
        print(f"\n{'='*60}")
        print(f"Load Test Configuration - {self.env_name}")
        print(f"{'='*60}")
        print(f"Endpoint: {self.endpoint_url}")
        print(f"Total Requests: {total_requests}")
        print(f"Concurrency: {concurrency}")
        print(f"Target RPS: {rps if rps else 'Unlimited'}")
        print(f"{'='*60}\n")
        
        start_time = time.time()
        
        # Calculate delay between requests if RPS is specified
        delay = (1.0 / rps) if rps else 0
        
        with ThreadPoolExecutor(max_workers=concurrency) as executor:
            futures = []
            
            for i in range(total_requests):
                future = executor.submit(self.send_request, i)
                futures.append(future)
                
                # Rate limiting
                if rps and (i + 1) % concurrency == 0:
                    time.sleep(delay * concurrency)
            
            # Collect results
            for future in as_completed(futures):
                result = future.result()
                self.results.append(result)
                
                # Print progress
                if len(self.results) % 10 == 0:
                    print(f"Progress: {len(self.results)}/{total_requests} requests completed")
        
        total_time = time.time() - start_time
        
        print(f"\nLoad test completed in {total_time:.2f} seconds")
        
        return self.analyze_results(total_time)
    
    def analyze_results(self, total_time):
        """Analyze test results and compute statistics"""
        successful = [r for r in self.results if r['success']]
        failed = [r for r in self.results if not r['success']]
        
        latencies = [r['latency_ms'] for r in successful]
        
        if not latencies:
            print("\n❌ All requests failed!")
            return None
        
        # Sort latencies for percentile calculations
        latencies.sort()
        
        def percentile(data, p):
            index = int(len(data) * p / 100)
            return data[min(index, len(data) - 1)]
        
        analysis = {
            'environment': self.env_name,
            'timestamp': datetime.utcnow().isoformat(),
            'total_requests': len(self.results),
            'successful_requests': len(successful),
            'failed_requests': len(failed),
            'success_rate': (len(successful) / len(self.results)) * 100,
            'total_time_seconds': total_time,
            'throughput_rps': len(self.results) / total_time,
            'latency': {
                'min': min(latencies),
                'max': max(latencies),
                'mean': statistics.mean(latencies),
                'median': statistics.median(latencies),
                'p50': percentile(latencies, 50),
                'p95': percentile(latencies, 95),
                'p99': percentile(latencies, 99),
                'stddev': statistics.stdev(latencies) if len(latencies) > 1 else 0
            },
            'errors': {}
        }
        
        # Categorize errors
        for r in failed:
            error_type = r.get('error', 'Unknown')
            analysis['errors'][error_type] = analysis['errors'].get(error_type, 0) + 1
        
        # Print summary
        self.print_summary(analysis)
        
        return analysis
    
    def print_summary(self, analysis):
        """Print formatted test summary"""
        print(f"\n{'='*60}")
        print(f"Test Results Summary - {analysis['environment']}")
        print(f"{'='*60}")
        print(f"\n📊 Overall Statistics:")
        print(f"  Total Requests:     {analysis['total_requests']}")
        print(f"  Successful:         {analysis['successful_requests']} ({analysis['success_rate']:.2f}%)")
        print(f"  Failed:             {analysis['failed_requests']}")
        print(f"  Total Time:         {analysis['total_time_seconds']:.2f}s")
        print(f"  Throughput:         {analysis['throughput_rps']:.2f} req/s")
        
        print(f"\n⏱️  Latency Statistics (ms):")
        lat = analysis['latency']
        print(f"  Min:                {lat['min']:.2f}")
        print(f"  Max:                {lat['max']:.2f}")
        print(f"  Mean:               {lat['mean']:.2f}")
        print(f"  Median (P50):       {lat['median']:.2f}")
        print(f"  P95:                {lat['p95']:.2f}")
        print(f"  P99:                {lat['p99']:.2f}")
        print(f"  Std Dev:            {lat['stddev']:.2f}")
        
        if analysis['errors']:
            print(f"\n❌ Errors:")
            for error_type, count in analysis['errors'].items():
                print(f"  {error_type}: {count}")
        
        print(f"\n{'='*60}\n")
    
    def save_results(self, filename):
        """Save detailed results to JSON file"""
        output = {
            'test_metadata': {
                'environment': self.env_name,
                'endpoint': self.endpoint_url,
                'timestamp': datetime.utcnow().isoformat()
            },
            'detailed_results': self.results
        }
        
        with open(filename, 'w') as f:
            json.dump(output, f, indent=2)
        
        print(f"✅ Detailed results saved to: {filename}")

def main():
    parser = argparse.ArgumentParser(description='Load test the order processing API')
    parser.add_argument('--endpoint', required=True, help='API endpoint URL')
    parser.add_argument('--env', required=True, choices=['localstack', 'aws'], 
                       help='Environment name')
    parser.add_argument('--requests', type=int, default=100, 
                       help='Total number of requests (default: 100)')
    parser.add_argument('--concurrency', type=int, default=10, 
                       help='Number of concurrent requests (default: 10)')
    parser.add_argument('--rps', type=int, default=None, 
                       help='Target requests per second (default: unlimited)')
    parser.add_argument('--output', default=None, 
                       help='Output file for results (default: results_{env}_{timestamp}.json)')
    
    args = parser.parse_args()
    
    # Create tester
    tester = LoadTester(args.endpoint, args.env)
    
    # Run test
    analysis = tester.run_load_test(
        total_requests=args.requests,
        concurrency=args.concurrency,
        rps=args.rps
    )
    
    # Save results
    if analysis:
        output_file = args.output or f"../results/load_test_{args.env}_{int(time.time())}.json"
        tester.save_results(output_file)
        
        # Also save analysis summary
        summary_file = output_file.replace('.json', '_summary.json')
        with open(summary_file, 'w') as f:
            json.dump(analysis, f, indent=2)
        print(f"✅ Analysis summary saved to: {summary_file}")

if __name__ == "__main__":
    main()

