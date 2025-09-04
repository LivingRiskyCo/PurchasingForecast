#!/usr/bin/env python3
"""
Simple debug script to isolate the pandas Series boolean error
"""

import pandas as pd
import numpy as np
from data_manager import DataManager
from forecast_engine import AdvancedForecastEngine, ForecastMethod
import os

def debug_simple_forecast():
    print("=== SIMPLE FORECAST DEBUG ===")
    
    test_file = "../New folder/Gridv95.xlsm"
    if not os.path.exists(test_file):
        print(f"❌ Test file not found: {test_file}")
        return
    
    print(f"✓ Test file found: {test_file}")
    
    # Load data
    data_manager = DataManager()
    
    # Load just a small sample of data
    print("\n--- Loading Sample Data ---")
    sales_data = data_manager.load_sales_data_efficient(test_file, max_rows=1000)
    print(f"✓ Sales data loaded: {len(sales_data)} records")
    
    # Get just one item to test
    item_column = 'SalesReceiptLineItemRefFullName'
    if item_column in sales_data.columns:
        unique_items = sales_data[item_column].dropna().unique()
        if len(unique_items) > 0:
            test_item = unique_items[0]
            print(f"✓ Testing with item: {test_item}")
            
            # Filter sales data for this item
            print(f"✓ Filtering sales data for item: {test_item}")
            item_sales = sales_data[sales_data[item_column] == test_item].copy()
            print(f"✓ Found {len(item_sales)} sales records for item {test_item}")
            
            if len(item_sales) > 0:
                # Test the forecast engine
                print(f"✓ Testing forecast engine...")
                forecast_engine = AdvancedForecastEngine()
                forecast_engine.forecast_period = 30
                
                try:
                    # Create a simple DataFrame with just this item
                    test_items_df = pd.DataFrame({'full_name': [test_item]})
                    print(f"✓ Test items DataFrame: {test_items_df}")
                    
                    results = forecast_engine.generate_forecast(
                        sales_data=sales_data,
                        items=test_items_df,
                        method=ForecastMethod.WEIGHTED_AVERAGE
                    )
                    print(f"✓ Forecast results: {len(results)} items")
                    
                except Exception as e:
                    print(f"❌ Error in forecast: {e}")
                    import traceback
                    traceback.print_exc()
            else:
                print(f"❌ No sales data found for item {test_item}")
        else:
            print("❌ No unique items found in sales data")
    else:
        print(f"❌ Item column {item_column} not found in sales data")

if __name__ == "__main__":
    debug_simple_forecast() 