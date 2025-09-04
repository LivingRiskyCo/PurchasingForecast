#!/usr/bin/env python3
"""
Debug script to identify data flow issues
"""

import pandas as pd
import numpy as np
import os
from data_manager import DataManager
from forecast_engine import AdvancedForecastEngine, ForecastMethod
from pricing_analyzer import PricingAnalyzer

def debug_data_flow():
    """Debug the complete data flow"""
    
    # Initialize components
    data_manager = DataManager()
    forecast_engine = AdvancedForecastEngine()
    pricing_analyzer = PricingAnalyzer()
    
    # Test file path
    test_file = "Gridv95.xlsm"  # Adjust this to your actual file
    
    print("=== DATA FLOW DEBUG ===")
    print(f"Testing with file: {test_file}")
    print(f"File exists: {os.path.exists(test_file)}")
    
    # 1. Load sales data
    print("\n=== 1. LOADING SALES DATA ===")
    try:
        sales_data = data_manager.load_all_sales_data(test_file)
        print(f"Sales data shape: {sales_data.shape}")
        print(f"Sales data columns: {list(sales_data.columns)}")
        print(f"Sales data head:")
        print(sales_data.head())
        
        # Check for item columns
        item_columns = [col for col in sales_data.columns if 'item' in col.lower() or 'name' in col.lower()]
        print(f"Item columns found: {item_columns}")
        
        # Check for amount columns
        amount_columns = [col for col in sales_data.columns if 'amount' in col.lower() or 'total' in col.lower()]
        print(f"Amount columns found: {amount_columns}")
        
        # Check for quantity columns
        quantity_columns = [col for col in sales_data.columns if 'quantity' in col.lower() or 'qty' in col.lower()]
        print(f"Quantity columns found: {quantity_columns}")
        
    except Exception as e:
        print(f"Error loading sales data: {e}")
        return
    
    # 2. Load inventory data
    print("\n=== 2. LOADING INVENTORY DATA ===")
    try:
        inventory_dict = data_manager.load_inventory_data_efficient(test_file)
        print(f"Inventory data type: {type(inventory_dict)}")
        print(f"Inventory data keys (first 10): {list(inventory_dict.keys())[:10]}")
        
        # Convert to DataFrame
        inventory_df = pd.DataFrame.from_dict(inventory_dict, orient='index')
        inventory_df.reset_index(inplace=True)
        inventory_df.rename(columns={'index': 'sku'}, inplace=True)
        
        print(f"Inventory DataFrame shape: {inventory_df.shape}")
        print(f"Inventory DataFrame columns: {list(inventory_df.columns)}")
        print(f"Inventory DataFrame head:")
        print(inventory_df.head())
        
        # Check for key columns
        if 'purchase_cost' in inventory_df.columns:
            print(f"purchase_cost column exists, sample values: {inventory_df['purchase_cost'].head()}")
        else:
            print("purchase_cost column NOT found")
            print(f"Available columns: {list(inventory_df.columns)}")
        
        if 'sku' in inventory_df.columns:
            print(f"sku column exists, sample values: {inventory_df['sku'].head()}")
        else:
            print("sku column NOT found")
        
    except Exception as e:
        print(f"Error loading inventory data: {e}")
        return
    
    # 3. Test ABC Classification
    print("\n=== 3. TESTING ABC CLASSIFICATION ===")
    try:
        abc_result = forecast_engine.calculate_abc_classification(sales_data, inventory_df)
        print(f"ABC classification result count: {len(abc_result)}")
        print(f"Sample ABC classifications: {list(abc_result.items())[:5]}")
        
    except Exception as e:
        print(f"Error in ABC classification: {e}")
    
    # 4. Test Forecast Generation
    print("\n=== 4. TESTING FORECAST GENERATION ===")
    try:
        # Get unique items from inventory
        if 'sku' in inventory_df.columns:
            unique_items = inventory_df['sku'].unique()
            print(f"Unique items in inventory: {len(unique_items)}")
            print(f"Sample items: {unique_items[:5]}")
            
            # Test forecast for first few items
            test_items = unique_items[:3]
            for item in test_items:
                print(f"\nTesting forecast for item: {item}")
                
                # Find item column in sales data
                item_column = None
                for col in ['ItemRefFullName', 'SalesReceiptLineItemRefFullName', 'InvoiceLineItemRefFullName']:
                    if col in sales_data.columns:
                        item_column = col
                        break
                
                if item_column:
                    item_sales = sales_data[sales_data[item_column] == item]
                    print(f"  Sales records for this item: {len(item_sales)}")
                    
                    if len(item_sales) > 0:
                        # Test time series preparation
                        ts_data = forecast_engine._prepare_time_series_data(item_sales)
                        print(f"  Time series data shape: {ts_data.shape}")
                        print(f"  Time series columns: {list(ts_data.columns)}")
                        
                        if len(ts_data) > 0:
                            # Test forecast method
                            forecast_result = forecast_engine._generate_method_forecast(ts_data, ForecastMethod.WEIGHTED_AVERAGE)
                            print(f"  Forecast result: {forecast_result}")
                        else:
                            print("  No time series data generated")
                    else:
                        print("  No sales data found for this item")
                else:
                    print("  No item column found in sales data")
        else:
            print("No sku column found in inventory data")
            
    except Exception as e:
        print(f"Error in forecast generation: {e}")
    
    # 5. Test Pricing Analysis
    print("\n=== 5. TESTING PRICING ANALYSIS ===")
    try:
        # Convert inventory DataFrame back to dict for pricing analyzer
        inventory_dict_for_pricing = {}
        for _, row in inventory_df.iterrows():
            sku = row['sku']
            inventory_dict_for_pricing[sku] = row.to_dict()
        
        print(f"Converted inventory dict keys: {list(inventory_dict_for_pricing.keys())[:5]}")
        
        # Test cost trends analysis
        cost_analysis = pricing_analyzer.analyze_cost_trends(sales_data, inventory_dict_for_pricing)
        print(f"Cost analysis result count: {len(cost_analysis)}")
        
        if cost_analysis:
            sample_item = list(cost_analysis.keys())[0]
            print(f"Sample cost analysis for {sample_item}: {cost_analysis[sample_item]}")
        
    except Exception as e:
        print(f"Error in pricing analysis: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_data_flow() 