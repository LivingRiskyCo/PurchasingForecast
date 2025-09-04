#!/usr/bin/env python3
"""
Test script for active items filter and days on hand calculation
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from data_manager import DataManager
from forecast_engine import ForecastEngine

def test_active_items_filter():
    """Test the active items filter functionality"""
    print("Testing Active Items Filter...")
    
    # Initialize components
    dm = DataManager()
    fe = ForecastEngine(dm)
    
    # Create sample inventory data with active/inactive items
    sample_inventory = {
        'Item A': {
            'item_name': 'Item A',
            'vendor': 'Vendor 1',
            'qty_on_hand': 100,
            'purchase_cost': 10.0,
            'is_active': True
        },
        'Item B': {
            'item_name': 'Item B', 
            'vendor': 'Vendor 1',
            'qty_on_hand': 50,
            'purchase_cost': 15.0,
            'is_active': False
        },
        'Item C': {
            'item_name': 'Item C',
            'vendor': 'Vendor 2', 
            'qty_on_hand': 75,
            'purchase_cost': 20.0,
            'is_active': True
        }
    }
    
    # Create sample sales data
    dates = pd.date_range(start='2023-01-01', end='2023-12-31', freq='D')
    sales_data = []
    
    for date in dates:
        # Item A has regular sales
        if np.random.random() < 0.1:  # 10% chance of sale
            sales_data.append({
                'ItemRefFullName': 'Item A',
                'SalesReceiptLineQuantity': np.random.randint(1, 5),
                'SalesReceiptLineAmount': np.random.randint(10, 50),
                'TxnDate': date
            })
        
        # Item C has occasional sales
        if np.random.random() < 0.05:  # 5% chance of sale
            sales_data.append({
                'ItemRefFullName': 'Item C',
                'SalesReceiptLineQuantity': np.random.randint(1, 3),
                'SalesReceiptLineAmount': np.random.randint(20, 60),
                'TxnDate': date
            })
    
    sales_df = pd.DataFrame(sales_data)
    
    print(f"Sample sales data shape: {sales_df.shape}")
    print(f"Sample inventory items: {list(sample_inventory.keys())}")
    
    # Test forecast with active items only
    print("\nTesting forecast with active items only...")
    result_active = fe.generate_forecast(
        sales_data=sales_df,
        forecast_periods=12,
        method='linear',
        active_items_only=True
    )
    
    print(f"Active items forecast result: {result_active}")
    
    # Test forecast with all items
    print("\nTesting forecast with all items...")
    result_all = fe.generate_forecast(
        sales_data=sales_df,
        forecast_periods=12,
        method='linear',
        active_items_only=False
    )
    
    print(f"All items forecast result: {result_all}")

def test_days_on_hand_calculation():
    """Test the days on hand calculation"""
    print("\nTesting Days On Hand Calculation...")
    
    # Create sample inventory item
    inventory_item = {
        'qty_on_hand': 100,
        'qty_on_order': 50,
        'qty_on_sales_order': 10
    }
    
    # Test with different average daily sales
    test_cases = [
        {'avg_daily_sales': 2, 'expected_days': 70},  # (100+50-10)/2 = 70
        {'avg_daily_sales': 5, 'expected_days': 28},  # (100+50-10)/5 = 28
        {'avg_daily_sales': 0, 'expected_days': 999}, # No sales activity
        {'avg_daily_sales': 10, 'expected_days': 14}  # (100+50-10)/10 = 14
    ]
    
    for case in test_cases:
        # Import the calculation method
        import sys
        sys.path.append('.')
        from enhanced_gui import EnhancedForecastGUI
        import tkinter as tk
        
        root = tk.Tk()
        app = EnhancedForecastGUI(root)
        
        # Calculate days on hand
        days_on_hand = app._calculate_days_on_hand(inventory_item, case['avg_daily_sales'])
        
        print(f"Avg Daily Sales: {case['avg_daily_sales']}, "
              f"Calculated Days: {days_on_hand:.1f}, "
              f"Expected: {case['expected_days']}")
        
        # Verify the calculation is reasonable
        if case['avg_daily_sales'] > 0:
            expected = (inventory_item['qty_on_hand'] + 
                       inventory_item['qty_on_order'] - 
                       inventory_item['qty_on_sales_order']) / case['avg_daily_sales']
            assert abs(days_on_hand - expected) < 0.1, f"Calculation error: {days_on_hand} vs {expected}"
        else:
            assert days_on_hand == 999, f"Should return 999 for no sales activity, got {days_on_hand}"
        
        root.destroy()
    
    print("Days on hand calculation tests passed!")

if __name__ == "__main__":
    test_active_items_filter()
    test_days_on_hand_calculation()
    print("\nAll tests completed!")
