#!/usr/bin/env python3
"""
Debug script to isolate the exact line causing the pandas Series boolean error
"""

import pandas as pd
import numpy as np
from data_manager import DataManager
from forecast_engine import AdvancedForecastEngine, ForecastMethod
import os
import traceback

def debug_exact_line():
    print("=== DEBUGGING EXACT LINE ===")
    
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
    
    # Test with a specific item
    test_item = "* T-:A104"
    print(f"✓ Testing with item: {test_item}")
    
    # Create a simple test DataFrame
    test_items = pd.DataFrame({'full_name': [test_item]})
    print(f"✓ Test items DataFrame: {test_items}")
    
    # Test forecast engine with detailed error tracking
    print("✓ Testing forecast engine with detailed error tracking...")
    
    try:
        forecast_engine = AdvancedForecastEngine()
        forecast_engine.forecast_period = 30
        
        # Add detailed logging to the generate_forecast method
        print("  - Creating forecast engine...")
        
        # Test the exact line that's causing the issue
        print("  - Testing item filtering...")
        
        # Find the sales item column
        sales_item_column = None
        for col in ['SalesReceiptLineItemRefFullName', 'InvoiceLineItemRefFullName', 'ItemRefFullName']:
            if col in sales_data.columns:
                sales_item_column = col
                break
        
        if sales_item_column is None:
            print("❌ No sales item column found")
            return
        
        print(f"  - Found sales item column: {sales_item_column}")
        
        # Test the exact filtering line
        print("  - Testing sales data filtering...")
        try:
            mask = sales_data[sales_item_column] == test_item
            print(f"  - Mask created successfully, shape: {mask.shape}")
            item_sales = sales_data[mask].copy()
            print(f"  - Item sales filtered successfully, shape: {item_sales.shape}")
        except Exception as e:
            print(f"❌ Error in sales data filtering: {e}")
            print(f"  - Exception type: {type(e)}")
            print(f"  - Traceback: {traceback.format_exc()}")
            return
        
        # Test the time series preparation
        print("  - Testing time series preparation...")
        try:
            ts_data = forecast_engine._prepare_time_series_data(item_sales)
            print(f"  - Time series data prepared successfully, shape: {ts_data.shape}")
        except Exception as e:
            print(f"❌ Error in time series preparation: {e}")
            print(f"  - Exception type: {type(e)}")
            print(f"  - Traceback: {traceback.format_exc()}")
            return
        
        # Test the weighted average forecast
        print("  - Testing weighted average forecast...")
        try:
            forecast_data = forecast_engine._weighted_average_forecast(ts_data, 30)
            print(f"  - Weighted average forecast completed successfully")
            if forecast_data:
                print(f"  - Forecast quantities: {forecast_data['quantities']}")
            else:
                print("  - No forecast data returned")
        except Exception as e:
            print(f"❌ Error in weighted average forecast: {e}")
            print(f"  - Exception type: {type(e)}")
            print(f"  - Traceback: {traceback.format_exc()}")
            return
        
        # Test the full generate_forecast method
        print("  - Testing full generate_forecast method...")
        try:
            results = forecast_engine.generate_forecast(
                sales_data=sales_data,
                items=test_items,
                method=ForecastMethod.WEIGHTED_AVERAGE
            )
            print(f"✓ Forecast results: {len(results)} items")
        except Exception as e:
            print(f"❌ Error in generate_forecast: {e}")
            print(f"  - Exception type: {type(e)}")
            print(f"  - Traceback: {traceback.format_exc()}")
            return
        
    except Exception as e:
        print(f"❌ Error in forecast engine: {e}")
        print(f"  - Exception type: {type(e)}")
        print(f"  - Traceback: {traceback.format_exc()}")

if __name__ == "__main__":
    debug_exact_line() 