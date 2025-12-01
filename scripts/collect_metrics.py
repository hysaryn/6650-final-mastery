#!/usr/bin/env python3
"""
Metrics Collection Script
Collects CloudWatch metrics from AWS for Lambda performance analysis
"""

import argparse
import json
import boto3
from datetime import datetime, timedelta

def collect_lambda_metrics(function_name, region, start_time, end_time):
    """
    Collect CloudWatch metrics for Lambda function
    
    Args:
        function_name: Name of the Lambda function
        region: AWS region
        start_time: Start datetime for metrics
        end_time: End datetime for metrics
    
    Returns:
        Dictionary containing collected metrics
    """
    cloudwatch = boto3.client('cloudwatch', region_name=region)
    
    metrics_to_collect = [
        ('Invocations', 'Sum'),
        ('Duration', 'Average'),
        ('Errors', 'Sum'),
        ('Throttles', 'Sum'),
        ('ConcurrentExecutions', 'Maximum'),
    ]
    
    collected_metrics = {
        'function_name': function_name,
        'region': region,
        'start_time': start_time.isoformat(),
        'end_time': end_time.isoformat(),
        'metrics': {}
    }
    
    for metric_name, stat in metrics_to_collect:
        try:
            response = cloudwatch.get_metric_statistics(
                Namespace='AWS/Lambda',
                MetricName=metric_name,
                Dimensions=[
                    {
                        'Name': 'FunctionName',
                        'Value': function_name
                    }
                ],
                StartTime=start_time,
                EndTime=end_time,
                Period=60,  # 1 minute granularity
                Statistics=[stat]
            )
            
            datapoints = sorted(response['Datapoints'], key=lambda x: x['Timestamp'])
            collected_metrics['metrics'][metric_name] = {
                'statistic': stat,
                'datapoints': [
                    {
                        'timestamp': dp['Timestamp'].isoformat(),
                        'value': dp.get(stat, 0)
                    }
                    for dp in datapoints
                ]
            }
            
            print(f"✅ Collected {len(datapoints)} datapoints for {metric_name}")
            
        except Exception as e:
            print(f"❌ Error collecting {metric_name}: {e}")
            collected_metrics['metrics'][metric_name] = {'error': str(e)}
    
    return collected_metrics

def collect_dynamodb_metrics(table_name, region, start_time, end_time):
    """
    Collect CloudWatch metrics for DynamoDB table
    
    Args:
        table_name: Name of the DynamoDB table
        region: AWS region
        start_time: Start datetime for metrics
        end_time: End datetime for metrics
    
    Returns:
        Dictionary containing collected metrics
    """
    cloudwatch = boto3.client('cloudwatch', region_name=region)
    
    metrics_to_collect = [
        ('ConsumedReadCapacityUnits', 'Sum'),
        ('ConsumedWriteCapacityUnits', 'Sum'),
        ('UserErrors', 'Sum'),
        ('SystemErrors', 'Sum'),
    ]
    
    collected_metrics = {
        'table_name': table_name,
        'region': region,
        'start_time': start_time.isoformat(),
        'end_time': end_time.isoformat(),
        'metrics': {}
    }
    
    for metric_name, stat in metrics_to_collect:
        try:
            response = cloudwatch.get_metric_statistics(
                Namespace='AWS/DynamoDB',
                MetricName=metric_name,
                Dimensions=[
                    {
                        'Name': 'TableName',
                        'Value': table_name
                    }
                ],
                StartTime=start_time,
                EndTime=end_time,
                Period=60,
                Statistics=[stat]
            )
            
            datapoints = sorted(response['Datapoints'], key=lambda x: x['Timestamp'])
            collected_metrics['metrics'][metric_name] = {
                'statistic': stat,
                'datapoints': [
                    {
                        'timestamp': dp['Timestamp'].isoformat(),
                        'value': dp.get(stat, 0)
                    }
                    for dp in datapoints
                ]
            }
            
            print(f"✅ Collected {len(datapoints)} datapoints for {metric_name}")
            
        except Exception as e:
            print(f"❌ Error collecting {metric_name}: {e}")
            collected_metrics['metrics'][metric_name] = {'error': str(e)}
    
    return collected_metrics

def main():
    parser = argparse.ArgumentParser(description='Collect CloudWatch metrics for analysis')
    parser.add_argument('--function-name', help='Lambda function name')
    parser.add_argument('--table-name', help='DynamoDB table name')
    parser.add_argument('--region', default='us-west-2', help='AWS region')
    parser.add_argument('--duration', type=int, default=60, 
                       help='Duration in minutes to collect metrics for (default: 60)')
    parser.add_argument('--output', required=True, help='Output JSON file')
    
    args = parser.parse_args()
    
    if not args.function_name and not args.table_name:
        print("❌ Must specify either --function-name or --table-name")
        return
    
    end_time = datetime.utcnow()
    start_time = end_time - timedelta(minutes=args.duration)
    
    print(f"\n{'='*60}")
    print(f"Collecting Metrics")
    print(f"{'='*60}")
    print(f"Time Range: {start_time.isoformat()} to {end_time.isoformat()}")
    print(f"Duration: {args.duration} minutes")
    print(f"{'='*60}\n")
    
    all_metrics = {
        'collection_timestamp': datetime.utcnow().isoformat(),
        'region': args.region
    }
    
    if args.function_name:
        print(f"\n📊 Collecting Lambda metrics for: {args.function_name}")
        all_metrics['lambda'] = collect_lambda_metrics(
            args.function_name, args.region, start_time, end_time
        )
    
    if args.table_name:
        print(f"\n📊 Collecting DynamoDB metrics for: {args.table_name}")
        all_metrics['dynamodb'] = collect_dynamodb_metrics(
            args.table_name, args.region, start_time, end_time
        )
    
    # Save results
    with open(args.output, 'w') as f:
        json.dump(all_metrics, f, indent=2)
    
    print(f"\n✅ Metrics saved to: {args.output}\n")

if __name__ == "__main__":
    main()

