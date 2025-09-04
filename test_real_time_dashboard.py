#!/usr/bin/env python3
"""
Test script for Real-Time Dashboard functionality
"""

import sys
import os
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import tkinter as tk
from tkinter import ttk

# Add the current directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from real_time_dashboard import RealTimeDashboard, DashboardMetrics
from data_manager import DataManager
from forecast_engine import AdvancedForecastEngine
from pricing_analyzer import PricingAnalyzer

def create_sample_data():
    """Create sample data for testing"""
    # Create sample sales data
    dates = pd.date_range(start='2024-01-01', end='2024-12-31', freq='D')
    vendors = ['Vendor A', 'Vendor B', 'Vendor C', 'Vendor D']
    items = [f'Item_{i:03d}' for i in range(1, 101)]
    
    sales_data = []
    for date in dates:
        # Create 5-15 sales per day
        num_sales = np.random.randint(5, 16)
        for _ in range(num_sales):
            vendor = np.random.choice(vendors)
            item = np.random.choice(items)
            quantity = np.random.randint(1, 11)
            amount = quantity * np.random.uniform(10, 100)
            
            sales_data.append({
                'txn_id': f'TXN_{date.strftime("%Y%m%d")}_{np.random.randint(1000, 9999)}',
                'item_name': item,
                'quantity': quantity,
                'amount': round(amount, 2),
                'date': date,
                'source': 'SalesReceipt',
                'vendor': vendor
            })
    
    sales_df = pd.DataFrame(sales_data)
    
    # Create sample inventory data
    inventory_data = []
    for i, item in enumerate(items):
        qty_on_hand = np.random.randint(0, 100)
        reorder_point = np.random.randint(10, 30)
        max_qty = reorder_point + np.random.randint(20, 50)
        cost = np.random.uniform(5, 50)
        
        inventory_data.append({
            'full_name': item,
            'item_name': item,
            'vendor': np.random.choice(vendors),
            'qty_on_hand': qty_on_hand,
            'qty_on_order': np.random.randint(0, 20),
            'qty_on_sales_order': np.random.randint(0, 10),
            'reorder_point': reorder_point,
            'maximum': max_qty,
            'min_lot': np.random.choice([1, 5, 10, 25]),
            'round_to': np.random.choice([1, 5, 10, 25]),
            'purchase_cost': round(cost, 2),
            'average_cost': round(cost * 1.1, 2),
            'purchase_desc': f'Description for {item}',
            'is_active': 1,
            'last_updated': datetime.now()
        })
    
    inventory_df = pd.DataFrame(inventory_data)
    
    return sales_df, inventory_df

def test_dashboard_metrics():
    """Test dashboard metrics calculation"""
    print("Testing Dashboard Metrics...")
    
    metrics = DashboardMetrics()
    
    # Test default values
    assert metrics.total_inventory_value == 0.0
    assert metrics.total_sales_today == 0.0
    assert metrics.low_stock_items == 0
    assert metrics.active_vendors == 0
    assert metrics.forecast_accuracy == 0.0
    assert isinstance(metrics.top_selling_items, list)
    assert isinstance(metrics.slow_moving_items, list)
    assert isinstance(metrics.vendor_performance, dict)
    
    print("✓ Dashboard Metrics initialization passed")

def test_dashboard_creation():
    """Test dashboard creation with sample data"""
    print("Testing Dashboard Creation...")
    
    # Create root window
    root = tk.Tk()
    root.withdraw()  # Hide the window
    
    try:
        # Create sample data
        sales_data, inventory_data = create_sample_data()
        
        # Create components
        data_manager = DataManager()
        forecast_engine = AdvancedForecastEngine()
        pricing_analyzer = PricingAnalyzer()
        
        # Create frame
        frame = ttk.Frame(root)
        
        # Create dashboard
        dashboard = RealTimeDashboard(frame, data_manager, forecast_engine, pricing_analyzer)
        
        # Update with sample data
        dashboard.update_data(sales_data, inventory_data)
        
        # Test that dashboard was created
        assert dashboard is not None
        assert hasattr(dashboard, 'sales_data')
        assert hasattr(dashboard, 'inventory_data')
        assert hasattr(dashboard, 'metric_labels')
        assert hasattr(dashboard, 'figures')
        assert hasattr(dashboard, 'canvases')
        
        print("✓ Dashboard creation passed")
        
        # Test metrics update
        dashboard._update_metrics()
        
        # Check that metrics were updated
        inventory_value_text = dashboard.metric_labels['inventory_value']['text']
        assert inventory_value_text != "$0"
        assert inventory_value_text.startswith("$")
        
        print("✓ Dashboard metrics update passed")
        
        # Test chart creation
        dashboard._plot_sales_trends()
        dashboard._plot_inventory_analysis()
        dashboard._plot_vendor_performance()
        
        print("✓ Dashboard chart creation passed")
        
        # Test drill-down functionality
        dashboard._update_drill_down()
        
        # Check that drill-down tree was populated
        if hasattr(dashboard, 'drill_tree'):
            children = dashboard.drill_tree.get_children()
            assert len(children) > 0
            
        print("✓ Dashboard drill-down functionality passed")
        
        # Stop dashboard
        dashboard.stop()
        
    except Exception as e:
        print(f"✗ Dashboard test failed: {e}")
        raise
    finally:
        root.destroy()

def test_dashboard_performance():
    """Test dashboard performance with larger datasets"""
    print("Testing Dashboard Performance...")
    
    # Create larger sample data
    dates = pd.date_range(start='2023-01-01', end='2024-12-31', freq='D')
    vendors = ['Vendor A', 'Vendor B', 'Vendor C', 'Vendor D', 'Vendor E']
    items = [f'Item_{i:03d}' for i in range(1, 501)]  # 500 items
    
    sales_data = []
    for date in dates:
        # Create 10-30 sales per day
        num_sales = np.random.randint(10, 31)
        for _ in range(num_sales):
            vendor = np.random.choice(vendors)
            item = np.random.choice(items)
            quantity = np.random.randint(1, 21)
            amount = quantity * np.random.uniform(5, 200)
            
            sales_data.append({
                'txn_id': f'TXN_{date.strftime("%Y%m%d")}_{np.random.randint(1000, 9999)}',
                'item_name': item,
                'quantity': quantity,
                'amount': round(amount, 2),
                'date': date,
                'source': 'SalesReceipt',
                'vendor': vendor
            })
    
    sales_df = pd.DataFrame(sales_data)
    
    # Create inventory data
    inventory_data = []
    for i, item in enumerate(items):
        qty_on_hand = np.random.randint(0, 200)
        reorder_point = np.random.randint(10, 50)
        max_qty = reorder_point + np.random.randint(30, 100)
        cost = np.random.uniform(1, 100)
        
        inventory_data.append({
            'full_name': item,
            'item_name': item,
            'vendor': np.random.choice(vendors),
            'qty_on_hand': qty_on_hand,
            'qty_on_order': np.random.randint(0, 50),
            'qty_on_sales_order': np.random.randint(0, 20),
            'reorder_point': reorder_point,
            'maximum': max_qty,
            'min_lot': np.random.choice([1, 5, 10, 25, 50]),
            'round_to': np.random.choice([1, 5, 10, 25, 50]),
            'purchase_cost': round(cost, 2),
            'average_cost': round(cost * 1.1, 2),
            'purchase_desc': f'Description for {item}',
            'is_active': 1,
            'last_updated': datetime.now()
        })
    
    inventory_df = pd.DataFrame(inventory_data)
    
    print(f"Created test data: {len(sales_df):,} sales records, {len(inventory_df)} inventory items")
    
    # Test performance
    import time
    start_time = time.time()
    
    # Create root window
    root = tk.Tk()
    root.withdraw()
    
    try:
        # Create components
        data_manager = DataManager()
        forecast_engine = AdvancedForecastEngine()
        pricing_analyzer = PricingAnalyzer()
        
        # Create frame
        frame = ttk.Frame(root)
        
        # Create dashboard
        dashboard = RealTimeDashboard(frame, data_manager, forecast_engine, pricing_analyzer)
        
        # Update with large dataset
        dashboard.update_data(sales_df, inventory_df)
        
        # Test chart generation performance
        chart_start = time.time()
        dashboard._plot_sales_trends()
        dashboard._plot_inventory_analysis()
        dashboard._plot_vendor_performance()
        chart_time = time.time() - chart_start
        
        print(f"Chart generation time: {chart_time:.2f} seconds")
        assert chart_time < 10.0  # Should complete within 10 seconds
        
        # Test drill-down performance
        drill_start = time.time()
        dashboard._update_drill_down()
        drill_time = time.time() - drill_start
        
        print(f"Drill-down generation time: {drill_time:.2f} seconds")
        assert drill_time < 5.0  # Should complete within 5 seconds
        
        # Stop dashboard
        dashboard.stop()
        
        total_time = time.time() - start_time
        print(f"Total dashboard test time: {total_time:.2f} seconds")
        
        print("✓ Dashboard performance test passed")
        
    except Exception as e:
        print(f"✗ Dashboard performance test failed: {e}")
        raise
    finally:
        root.destroy()

def main():
    """Run all dashboard tests"""
    print("=" * 60)
    print("REAL-TIME DASHBOARD TEST SUITE")
    print("=" * 60)
    
    try:
        test_dashboard_metrics()
        test_dashboard_creation()
        test_dashboard_performance()
        
        print("\n" + "=" * 60)
        print("ALL TESTS PASSED! ✅")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main()) 