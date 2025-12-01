#!/usr/bin/env python3
"""
Visualization Script
Generates charts comparing LocalStack vs AWS performance
"""

import json
import argparse
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend for macOS compatibility
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

def load_results(file_path):
    """Load test results from JSON file"""
    with open(file_path, 'r') as f:
        return json.load(f)

def plot_latency_comparison(localstack_file, aws_file, output_dir):
    """
    Create latency comparison charts
    """
    print("📊 Generating latency comparison charts...")
    
    ls_data = load_results(localstack_file)
    aws_data = load_results(aws_file)
    
    # Create figure with subplots
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    fig.suptitle('LocalStack vs AWS Performance Comparison', fontsize=16, fontweight='bold')
    
    # 1. Bar chart: Mean latency comparison
    ax1 = axes[0, 0]
    environments = ['LocalStack', 'AWS']
    mean_latencies = [
        ls_data['latency']['mean'],
        aws_data['latency']['mean']
    ]
    colors = ['#3498db', '#e74c3c']
    bars = ax1.bar(environments, mean_latencies, color=colors, alpha=0.7, edgecolor='black')
    ax1.set_ylabel('Latency (ms)', fontsize=12)
    ax1.set_title('Mean Latency Comparison', fontsize=14, fontweight='bold')
    ax1.grid(axis='y', alpha=0.3)
    
    # Add value labels on bars
    for bar in bars:
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.2f}ms',
                ha='center', va='bottom', fontweight='bold')
    
    # 2. Percentile comparison
    ax2 = axes[0, 1]
    percentiles = ['P50', 'P95', 'P99']
    ls_percentiles = [
        ls_data['latency']['p50'],
        ls_data['latency']['p95'],
        ls_data['latency']['p99']
    ]
    aws_percentiles = [
        aws_data['latency']['p50'],
        aws_data['latency']['p95'],
        aws_data['latency']['p99']
    ]
    
    x = np.arange(len(percentiles))
    width = 0.35
    
    bars1 = ax2.bar(x - width/2, ls_percentiles, width, label='LocalStack', 
                    color='#3498db', alpha=0.7, edgecolor='black')
    bars2 = ax2.bar(x + width/2, aws_percentiles, width, label='AWS', 
                    color='#e74c3c', alpha=0.7, edgecolor='black')
    
    ax2.set_ylabel('Latency (ms)', fontsize=12)
    ax2.set_title('Latency Percentiles', fontsize=14, fontweight='bold')
    ax2.set_xticks(x)
    ax2.set_xticklabels(percentiles)
    ax2.legend()
    ax2.grid(axis='y', alpha=0.3)
    
    # 3. Success rate comparison
    ax3 = axes[1, 0]
    success_rates = [
        ls_data['success_rate'],
        aws_data['success_rate']
    ]
    bars = ax3.bar(environments, success_rates, color=colors, alpha=0.7, edgecolor='black')
    ax3.set_ylabel('Success Rate (%)', fontsize=12)
    ax3.set_title('Request Success Rate', fontsize=14, fontweight='bold')
    ax3.set_ylim([0, 105])
    ax3.grid(axis='y', alpha=0.3)
    
    for bar in bars:
        height = bar.get_height()
        ax3.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.2f}%',
                ha='center', va='bottom', fontweight='bold')
    
    # 4. Throughput comparison
    ax4 = axes[1, 1]
    throughputs = [
        ls_data['throughput_rps'],
        aws_data['throughput_rps']
    ]
    bars = ax4.bar(environments, throughputs, color=colors, alpha=0.7, edgecolor='black')
    ax4.set_ylabel('Throughput (req/s)', fontsize=12)
    ax4.set_title('Throughput Comparison', fontsize=14, fontweight='bold')
    ax4.grid(axis='y', alpha=0.3)
    
    for bar in bars:
        height = bar.get_height()
        ax4.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.2f}',
                ha='center', va='bottom', fontweight='bold')
    
    plt.tight_layout()
    output_path = Path(output_dir) / 'latency_comparison.png'
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"✅ Saved: {output_path}")
    plt.close()

def plot_latency_distribution(localstack_file, aws_file, output_dir):
    """
    Create latency distribution (CDF) plot
    """
    print("📊 Generating latency distribution (CDF)...")
    
    ls_data = load_results(localstack_file)
    aws_data = load_results(aws_file)
    
    # Extract latencies from detailed results
    ls_latencies = [r['latency_ms'] for r in ls_data.get('detailed_results', []) if r['success']]
    aws_latencies = [r['latency_ms'] for r in aws_data.get('detailed_results', []) if r['success']]
    
    if not ls_latencies or not aws_latencies:
        print("⚠️  No detailed results found for distribution plot")
        return
    
    fig, ax = plt.subplots(figsize=(12, 7))
    
    # Create CDF for LocalStack
    ls_sorted = np.sort(ls_latencies)
    ls_cdf = np.arange(1, len(ls_sorted) + 1) / len(ls_sorted) * 100
    ax.plot(ls_sorted, ls_cdf, label='LocalStack', linewidth=2, color='#3498db')
    
    # Create CDF for AWS
    aws_sorted = np.sort(aws_latencies)
    aws_cdf = np.arange(1, len(aws_sorted) + 1) / len(aws_sorted) * 100
    ax.plot(aws_sorted, aws_cdf, label='AWS', linewidth=2, color='#e74c3c')
    
    # Add percentile lines
    for percentile in [50, 95, 99]:
        ax.axhline(y=percentile, color='gray', linestyle='--', alpha=0.5, linewidth=1)
        ax.text(ax.get_xlim()[1] * 0.95, percentile, f'P{percentile}', 
                verticalalignment='bottom', fontsize=9, color='gray')
    
    ax.set_xlabel('Latency (ms)', fontsize=12)
    ax.set_ylabel('Cumulative Probability (%)', fontsize=12)
    ax.set_title('Latency Distribution (CDF): LocalStack vs AWS', 
                fontsize=14, fontweight='bold')
    ax.legend(fontsize=11)
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    output_path = Path(output_dir) / 'latency_distribution_cdf.png'
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"✅ Saved: {output_path}")
    plt.close()

def generate_summary_table(localstack_file, aws_file, output_dir):
    """
    Generate a comparison summary table (as image)
    """
    print("📊 Generating summary comparison table...")
    
    ls_data = load_results(localstack_file)
    aws_data = load_results(aws_file)
    
    # Prepare data for table
    metrics = [
        'Total Requests',
        'Success Rate (%)',
        'Mean Latency (ms)',
        'Median Latency (ms)',
        'P95 Latency (ms)',
        'P99 Latency (ms)',
        'Max Latency (ms)',
        'Throughput (req/s)'
    ]
    
    localstack_values = [
        ls_data['total_requests'],
        f"{ls_data['success_rate']:.2f}",
        f"{ls_data['latency']['mean']:.2f}",
        f"{ls_data['latency']['median']:.2f}",
        f"{ls_data['latency']['p95']:.2f}",
        f"{ls_data['latency']['p99']:.2f}",
        f"{ls_data['latency']['max']:.2f}",
        f"{ls_data['throughput_rps']:.2f}"
    ]
    
    aws_values = [
        aws_data['total_requests'],
        f"{aws_data['success_rate']:.2f}",
        f"{aws_data['latency']['mean']:.2f}",
        f"{aws_data['latency']['median']:.2f}",
        f"{aws_data['latency']['p95']:.2f}",
        f"{aws_data['latency']['p99']:.2f}",
        f"{aws_data['latency']['max']:.2f}",
        f"{aws_data['throughput_rps']:.2f}"
    ]
    
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.axis('tight')
    ax.axis('off')
    
    table_data = []
    for i, metric in enumerate(metrics):
        table_data.append([metric, localstack_values[i], aws_values[i]])
    
    table = ax.table(cellText=table_data,
                    colLabels=['Metric', 'LocalStack', 'AWS'],
                    cellLoc='center',
                    loc='center',
                    colWidths=[0.4, 0.3, 0.3])
    
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1, 2)
    
    # Style header row
    for i in range(3):
        table[(0, i)].set_facecolor('#34495e')
        table[(0, i)].set_text_props(weight='bold', color='white')
    
    # Alternate row colors
    for i in range(1, len(table_data) + 1):
        if i % 2 == 0:
            for j in range(3):
                table[(i, j)].set_facecolor('#ecf0f1')
    
    plt.title('Performance Comparison Summary', fontsize=14, fontweight='bold', pad=20)
    
    output_path = Path(output_dir) / 'summary_table.png'
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"✅ Saved: {output_path}")
    plt.close()

def main():
    parser = argparse.ArgumentParser(description='Generate visualization charts')
    parser.add_argument('--localstack', required=True, help='LocalStack results JSON file')
    parser.add_argument('--aws', required=True, help='AWS results JSON file')
    parser.add_argument('--output-dir', default='../visualizations', 
                       help='Output directory for charts')
    
    args = parser.parse_args()
    
    # Create output directory
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"\n{'='*60}")
    print(f"Generating Visualizations")
    print(f"{'='*60}")
    print(f"LocalStack Data: {args.localstack}")
    print(f"AWS Data: {args.aws}")
    print(f"Output Directory: {output_dir}")
    print(f"{'='*60}\n")
    
    # Generate all visualizations
    plot_latency_comparison(args.localstack, args.aws, output_dir)
    plot_latency_distribution(args.localstack, args.aws, output_dir)
    generate_summary_table(args.localstack, args.aws, output_dir)
    
    print(f"\n✅ All visualizations generated successfully!\n")

if __name__ == "__main__":
    main()

