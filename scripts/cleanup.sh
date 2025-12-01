#!/bin/bash
# Cleanup script - Destroy infrastructure in both environments

set -e

echo "========================================"
echo "Cleanup Script"
echo "========================================"
echo ""

# Function to cleanup LocalStack
cleanup_localstack() {
    echo "🧹 Cleaning up LocalStack..."
    
    # Destroy Terraform resources
    if [ -d "../terraform/localstack" ]; then
        cd ../terraform/localstack
        if [ -f "terraform.tfstate" ]; then
            terraform destroy -auto-approve || echo "⚠️  Terraform destroy failed or nothing to destroy"
        fi
        cd ../../scripts
    fi
    
    # Stop LocalStack container
    if docker ps | grep -q localstack-final-mastery; then
        echo "Stopping LocalStack container..."
        docker stop localstack-final-mastery
        echo "✅ LocalStack container stopped"
    else
        echo "ℹ️  LocalStack container not running"
    fi
}

# Function to cleanup AWS
cleanup_aws() {
    echo "🧹 Cleaning up AWS resources..."
    
    if [ -d "../terraform/aws" ]; then
        cd ../terraform/aws
        if [ -f "terraform.tfstate" ]; then
            echo "⚠️  WARNING: This will destroy AWS resources!"
            read -p "Confirm AWS cleanup? (y/n) " -n 1 -r
            echo
            if [[ $REPLY =~ ^[Yy]$ ]]; then
                terraform destroy -auto-approve
                echo "✅ AWS resources destroyed"
            else
                echo "❌ AWS cleanup cancelled"
            fi
        else
            echo "ℹ️  No AWS resources to cleanup"
        fi
        cd ../../scripts
    fi
}

# Main menu
echo "Select cleanup option:"
echo "1) LocalStack only"
echo "2) AWS only"
echo "3) Both LocalStack and AWS"
echo "4) Cancel"
echo ""
read -p "Enter choice (1-4): " -n 1 -r
echo
echo ""

case $REPLY in
    1)
        cleanup_localstack
        ;;
    2)
        cleanup_aws
        ;;
    3)
        cleanup_localstack
        cleanup_aws
        ;;
    4)
        echo "❌ Cleanup cancelled"
        exit 0
        ;;
    *)
        echo "❌ Invalid choice"
        exit 1
        ;;
esac

echo ""
echo "========================================"
echo "✅ Cleanup Complete"
echo "========================================"

