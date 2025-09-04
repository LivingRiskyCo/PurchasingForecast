#!/usr/bin/env python3
"""
Debug script to identify why forecasts are returning zero results
"""

import pandas as pd
import numpy as np
from data_manager import DataManager
from forecast_engine import AdvancedForecastEngine, ForecastMethod

def debug_forecast_zero():
    """Debug why forecasts are returning zero results"""
    
    data_manager = DataManager()
    forecast_engine = AdvancedForecastEngine()
    test_file = "../New folder/Gridv95.xlsm"
    
    print("=== FORECAST ZERO RESULTS DEBUG ===")
    print(f"Testing file: {test_file}")
    
    try:
        # 1. Load sales data
        print("\n=== 1. LOADING SALES DATA ===")
        sales_data = data_manager.load_all_sales_data(test_file)
        print(f"Sales data shape: {sales_data.shape}")
        print(f"Sales data columns: {list(sales_data.columns)}")
        
        # Check for item columns
        item_columns = [col for col in sales_data.columns if 'item' in col.lower() or 'name' in col.lower()]
        print(f"Item columns found: {item_columns}")
        
        # Check for amount columns
        amount_columns = [col for col in sales_data.columns if 'amount' in col.lower() or 'total' in col.lower()]
        print(f"Amount columns found: {amount_columns}")
        
        # Check for quantity columns
        quantity_columns = [col for col in sales_data.columns if 'quantity' in col.lower() or 'qty' in col.lower()]
        print(f"Quantity columns found: {quantity_columns}")
        
        if len(sales_data) == 0:
            print("ERROR: No sales data loaded!")
            return
        
        # 2. Load inventory data
        print("\n=== 2. LOADING INVENTORY DATA ===")
        inventory_dict = data_manager.load_inventory_data_efficient(test_file)
        inventory_df = pd.DataFrame.from_dict(inventory_dict, orient='index')
        inventory_df.reset_index(inplace=True)
        inventory_df.rename(columns={'index': 'sku'}, inplace=True)
        
        print(f"Inventory data shape: {inventory_df.shape}")
        print(f"Inventory columns: {list(inventory_df.columns)}")
        
        # 3. Test item matching
        print("\n=== 3. TESTING ITEM MATCHING ===")
        
        # Get sample items from inventory
        sample_items = inventory_df['sku'].head(5).tolist()
        print(f"Sample inventory items: {sample_items}")
        
        # Find item column in sales data
        sales_item_column = None
        for col in ['ItemRefFullName', 'SalesReceiptLineItemRefFullName', 'InvoiceLineItemRefFullName']:
            if col in sales_data.columns:
                sales_item_column = col
                break
        
        if sales_item_column:
            print(f"Using sales item column: {sales_item_column}")
            
            # Check if sample items exist in sales data
            for item in sample_items:
                item_sales = sales_data[sales_data[sales_item_column] == item]
                print(f"  {item}: {len(item_sales)} sales records")
                
                if len(item_sales) > 0:
                    print(f"    Sample sales data columns: {list(item_sales.columns)}")
                    print(f"    Sample sales data head:")
                    print(item_sales.head())
        else:
            print("ERROR: No item column found in sales data!")
            return
        
        # 4. Test ABC classification
        print("\n=== 4. TESTING ABC CLASSIFICATION ===")
        try:
            abc_result = forecast_engine.calculate_abc_classification(sales_data, inventory_df)
            print(f"ABC classification result count: {len(abc_result)}")
            if abc_result:
                print(f"Sample ABC classifications: {list(abc_result.items())[:5]}")
            else:
                print("WARNING: No ABC classifications generated!")
        except Exception as e:
            print(f"Error in ABC classification: {e}")
            import traceback
            traceback.print_exc()
        
        # 5. Test individual item forecast
        print("\n=== 5. TESTING INDIVIDUAL ITEM FORECAST ===")
        
        # Find items that have sales data
        items_with_sales = []
        for item in sample_items:
            item_sales = sales_data[sales_data[sales_item_column] == item]
            if len(item_sales) > 0:
                items_with_sales.append(item)
        
        print(f"Items with sales data: {items_with_sales}")
        
        if items_with_sales:
            test_item = items_with_sales[0]
            print(f"\nTesting forecast for item: {test_item}")
            
            # Get sales data for this item
            item_sales = sales_data[sales_data[sales_item_column] == test_item]
            print(f"Sales records for {test_item}: {len(item_sales)}")
            
            # Test time series preparation
            try:
                ts_data = forecast_engine._prepare_time_series_data(item_sales)
                print(f"Time series data shape: {ts_data.shape}")
                print(f"Time series columns: {list(ts_data.columns)}")
                
                if len(ts_data) > 0:
                    print(f"Time series data head:")
                    print(ts_data.head())
                    
                    # Test forecast method
                    forecast_result = forecast_engine._generate_method_forecast(ts_data, ForecastMethod.WEIGHTED_AVERAGE)
                    print(f"Forecast result: {forecast_result}")
                else:
                    print("WARNING: No time series data generated!")
                    
            except Exception as e:
                print(f"Error in time series preparation: {e}")
                import traceback
                traceback.print_exc()
        else:
            print("WARNING: No items found with sales data!")
        
        # 6. Test full forecast generation
        print("\n=== 6. TESTING FULL FORECAST GENERATION ===")
        try:
            results = forecast_engine.generate_forecast(
                sales_data=sales_data,
                items=inventory_df,
                method=ForecastMethod.WEIGHTED_AVERAGE
            )
            print(f"Full forecast results count: {len(results)}")
            
            if results:
                print(f"Sample forecast result:")
                print(f"  Item: {results[0].item_name}")
                print(f"  Quantities: {results[0].quantities}")
                print(f"  Amounts: {results[0].amounts}")
                print(f"  ABC Class: {results[0].abc_class}")
            else:
                print("WARNING: No forecast results generated!")
                
        except Exception as e:
            print(f"Error in full forecast generation: {e}")
            import traceback
            traceback.print_exc()
        
        # 7. Check for data quality issues
        print("\n=== 7. DATA QUALITY CHECKS ===")
        
        # Check for null values in key columns
        if sales_item_column:
            null_items = sales_data[sales_item_column].isnull().sum()
            print(f"Null values in {sales_item_column}: {null_items}")
        
        # Check for empty strings
        if sales_item_column:
            empty_items = (sales_data[sales_item_column] == '').sum()
            print(f"Empty strings in {sales_item_column}: {empty_items}")
        
        # Check for unique items
        if sales_item_column:
            unique_items = sales_data[sales_item_column].nunique()
            print(f"Unique items in sales data: {unique_items}")
        
        # Check for items that exist in both sales and inventory
        if sales_item_column:
            sales_items = set(sales_data[sales_item_column].unique())
            inventory_items = set(inventory_df['sku'].unique())
            common_items = sales_items.intersection(inventory_items)
            print(f"Items in both sales and inventory: {len(common_items)}")
            print(f"Items only in sales: {len(sales_items - inventory_items)}")
            print(f"Items only in inventory: {len(inventory_items - sales_items)}")
        
    except Exception as e:
        print(f"Error in debug: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_forecast_zero() 