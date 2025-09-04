#!/usr/bin/env python3
"""
Test script for Advanced Analytics functionality
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sys
import os

# Add the current directory to the path so we can import our modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from advanced_analytics import AdvancedAnalytics

def create_sample_data():
    """Create sample sales and inventory data for testing"""
    
    # Create sample sales data
    np.random.seed(42)  # For reproducible results
    
    # Generate dates for the last 2 years
    end_date = datetime.now()
    start_date = end_date - timedelta(days=730)
    dates = pd.date_range(start=start_date, end=end_date, freq='D')
    
    # Create sample items
    items = [
        'Item-A-001', 'Item-A-002', 'Item-A-003',  # A class items
        'Item-B-001', 'Item-B-002', 'Item-B-003', 'Item-B-004',  # B class items
        'Item-C-001', 'Item-C-002', 'Item-C-003', 'Item-C-004', 'Item-C-005'  # C class items
    ]
    
    # Generate sales data
    sales_records = []
    for date in dates:
        # Randomly select items to sell on each date
        num_transactions = np.random.poisson(5)  # Average 5 transactions per day
        
        for _ in range(num_transactions):
            item = np.random.choice(items)
            quantity = np.random.randint(1, 10)
            amount = quantity * np.random.uniform(10, 100)
            
            sales_records.append({
                'TxnDate': date,
                'ItemRefFullName': item,
                'SalesReceiptLineQuantity': quantity,
                'SalesReceiptLineAmount': amount,
                'TxnID': f"TXN-{date.strftime('%Y%m%d')}-{np.random.randint(1000, 9999)}"
            })
    
    sales_data = pd.DataFrame(sales_records)
    
    # Create sample inventory data
    inventory_data = {}
    vendors = ['Vendor-A', 'Vendor-B', 'Vendor-C']
    
    for item in items:
        abc_class = 'A' if 'A-' in item else 'B' if 'B-' in item else 'C'
        vendor = np.random.choice(vendors)
        purchase_cost = np.random.uniform(5, 50)
        
        inventory_data[item] = {
            'qty_on_hand': np.random.randint(10, 100),
            'purchase_cost': purchase_cost,
            'vendor': vendor,
            'average_cost': purchase_cost * np.random.uniform(0.9, 1.1),
            'qty_on_order': np.random.randint(0, 20),
            'qty_on_sales_order': np.random.randint(0, 10)
        }
    
    # Create ABC classification
    abc_classification = {}
    for item in items:
        if 'A-' in item:
            abc_classification[item] = 'A'
        elif 'B-' in item:
            abc_classification[item] = 'B'
        else:
            abc_classification[item] = 'C'
    
    return sales_data, inventory_data, abc_classification

def test_advanced_analytics():
    """Test the advanced analytics functionality"""
    print("Testing Advanced Analytics Module...")
    print("=" * 50)
    
    # Create sample data
    print("Creating sample data...")
    sales_data, inventory_data, abc_classification = create_sample_data()
    
    print(f"Created {len(sales_data)} sales records")
    print(f"Created {len(inventory_data)} inventory items")
    print(f"ABC classification: {len(abc_classification)} items")
    
    # Initialize analytics
    print("\nInitializing Advanced Analytics...")
    analytics = AdvancedAnalytics()
    
    # Test inventory turnover analysis
    print("\n1. Testing Inventory Turnover Analysis...")
    try:
        turnover_metrics = analytics.analyze_inventory_turnover(sales_data, inventory_data, abc_classification)
        print(f"✓ Turnover analysis completed: {len(turnover_metrics)} items analyzed")
        
        # Show some sample results
        for metric in turnover_metrics[:3]:
            print(f"  - {metric.item_name}: {metric.turnover_rate:.2f} turnover rate, {metric.performance_rating} performance")
            
    except Exception as e:
        print(f"✗ Error in turnover analysis: {e}")
        return False
    
    # Test carrying costs calculation
    print("\n2. Testing Carrying Costs Calculation...")
    try:
        carrying_costs = analytics.calculate_carrying_costs(inventory_data, turnover_metrics)
        print(f"✓ Carrying costs calculated: {len(carrying_costs)} items")
        
        # Show some sample results
        for cost in carrying_costs[:3]:
            print(f"  - {cost.item_name}: ${cost.annual_carrying_cost:.2f} annual cost ({cost.total_cost_percentage:.1f}%)")
            
    except Exception as e:
        print(f"✗ Error in carrying costs calculation: {e}")
        return False
    
    # Test supplier performance analysis
    print("\n3. Testing Supplier Performance Analysis...")
    try:
        supplier_metrics = analytics.analyze_supplier_performance(sales_data, inventory_data)
        print(f"✓ Supplier analysis completed: {len(supplier_metrics)} suppliers")
        
        # Show some sample results
        for supplier in supplier_metrics:
            print(f"  - {supplier.supplier_name}: {supplier.performance_score:.1%} performance, {supplier.risk_level} risk")
            
    except Exception as e:
        print(f"✗ Error in supplier performance analysis: {e}")
        return False
    
    # Test demand variability analysis
    print("\n4. Testing Demand Variability Analysis...")
    try:
        demand_variability = analytics.analyze_demand_variability(sales_data, inventory_data, {})
        print(f"✓ Demand variability analysis completed: {len(demand_variability)} items")
        
        # Show some sample results
        for variability in demand_variability[:3]:
            print(f"  - {variability.item_name}: {variability.variability_rating} variability (CV: {variability.coefficient_of_variation:.2f})")
            
    except Exception as e:
        print(f"✗ Error in demand variability analysis: {e}")
        return False
    
    # Test comprehensive analytics report
    print("\n5. Testing Comprehensive Analytics Report...")
    try:
        analytics_report = analytics.generate_analytics_report(sales_data, inventory_data, abc_classification, {})
        print(f"✓ Comprehensive report generated successfully")
        
        # Show summary
        summary = analytics_report['summary']
        print(f"  - Total items analyzed: {summary['total_items_analyzed']}")
        print(f"  - Average turnover rate: {summary['avg_turnover_rate']:.2f}")
        print(f"  - Average carrying cost %: {summary['avg_carrying_cost_percentage']:.1f}%")
        print(f"  - Total suppliers: {summary['total_suppliers']}")
        print(f"  - High variability items: {summary['high_variability_items']}")
        
    except Exception as e:
        print(f"✗ Error in comprehensive report generation: {e}")
        return False
    
    # Test Excel export
    print("\n6. Testing Excel Export...")
    try:
        output_file = "test_analytics_report.xlsx"
        analytics.export_analytics_to_excel(analytics_report, output_file)
        print(f"✓ Analytics report exported to {output_file}")
        
        # Clean up test file
        if os.path.exists(output_file):
            os.remove(output_file)
            print(f"✓ Test file cleaned up")
            
    except Exception as e:
        print(f"✗ Error in Excel export: {e}")
        return False
    
    print("\n" + "=" * 50)
    print("✓ All Advanced Analytics tests passed successfully!")
    return True

def test_performance():
    """Test performance with larger dataset"""
    print("\nTesting Performance with Larger Dataset...")
    print("=" * 50)
    
    # Create larger dataset
    np.random.seed(42)
    
    # Generate more items
    items = [f"Item-{chr(65+i//10)}{chr(65+i%10)}-{j:03d}" for i in range(26) for j in range(1, 21)]
    
    # Generate more sales data
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365)
    dates = pd.date_range(start=start_date, end=end_date, freq='D')
    
    sales_records = []
    for date in dates:
        num_transactions = np.random.poisson(20)  # More transactions per day
        
        for _ in range(num_transactions):
            item = np.random.choice(items)
            quantity = np.random.randint(1, 15)
            amount = quantity * np.random.uniform(5, 200)
            
            sales_records.append({
                'TxnDate': date,
                'ItemRefFullName': item,
                'SalesReceiptLineQuantity': quantity,
                'SalesReceiptLineAmount': amount,
                'TxnID': f"TXN-{date.strftime('%Y%m%d')}-{np.random.randint(1000, 9999)}"
            })
    
    sales_data = pd.DataFrame(sales_records)
    
    # Create inventory data
    inventory_data = {}
    vendors = ['Vendor-A', 'Vendor-B', 'Vendor-C', 'Vendor-D', 'Vendor-E']
    
    for item in items:
        vendor = np.random.choice(vendors)
        purchase_cost = np.random.uniform(5, 100)
        
        inventory_data[item] = {
            'qty_on_hand': np.random.randint(5, 150),
            'purchase_cost': purchase_cost,
            'vendor': vendor,
            'average_cost': purchase_cost * np.random.uniform(0.8, 1.2),
            'qty_on_order': np.random.randint(0, 30),
            'qty_on_sales_order': np.random.randint(0, 15)
        }
    
    # Create ABC classification
    abc_classification = {}
    for i, item in enumerate(items):
        if i < len(items) * 0.2:  # 20% A class
            abc_classification[item] = 'A'
        elif i < len(items) * 0.5:  # 30% B class
            abc_classification[item] = 'B'
        else:  # 50% C class
            abc_classification[item] = 'C'
    
    print(f"Created larger dataset:")
    print(f"  - {len(sales_data)} sales records")
    print(f"  - {len(inventory_data)} inventory items")
    print(f"  - {len(abc_classification)} ABC classifications")
    
    # Test performance
    import time
    analytics = AdvancedAnalytics()
    
    start_time = time.time()
    analytics_report = analytics.generate_analytics_report(sales_data, inventory_data, abc_classification, {})
    end_time = time.time()
    
    print(f"\nPerformance test completed in {end_time - start_time:.2f} seconds")
    
    # Show results
    summary = analytics_report['summary']
    print(f"Results:")
    print(f"  - Items analyzed: {summary['total_items_analyzed']}")
    print(f"  - Average turnover: {summary['avg_turnover_rate']:.2f}")
    print(f"  - Average carrying cost: {summary['avg_carrying_cost_percentage']:.1f}%")
    print(f"  - Suppliers analyzed: {summary['total_suppliers']}")
    print(f"  - High variability items: {summary['high_variability_items']}")
    
    return True

if __name__ == "__main__":
    print("Advanced Analytics Test Suite")
    print("=" * 50)
    
    # Run basic functionality tests
    if test_advanced_analytics():
        print("\nBasic functionality tests passed!")
        
        # Run performance tests
        if test_performance():
            print("\nPerformance tests passed!")
            print("\n✓ All tests completed successfully!")
        else:
            print("\n✗ Performance tests failed!")
    else:
        print("\n✗ Basic functionality tests failed!") 