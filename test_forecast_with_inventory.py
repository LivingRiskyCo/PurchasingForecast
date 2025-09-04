#!/usr/bin/env python3
"""
Test forecasting with correct inventory data
"""

import pandas as pd
from data_manager import DataManager
from forecast_engine import AdvancedForecastEngine, ForecastMethod
import os

def test_forecast_with_inventory():
    """Test forecasting with proper inventory data"""
    
    print("=== TESTING FORECAST WITH INVENTORY ===")
    
    test_file = "../New folder/Gridv95.xlsm"
    print(f"File path: {test_file}")
    
    if not os.path.exists(test_file):
        print("File not found!")
        return
    
    try:
        # Load data
        print("\n--- Loading data ---")
        data_manager = DataManager()
        
        # Load inventory data
        inventory_dict = data_manager.load_inventory_data_efficient(test_file)
        print(f"✓ Inventory loaded: {len(inventory_dict)} items")
        
        # Convert to DataFrame
        inventory_df = pd.DataFrame.from_dict(inventory_dict, orient='index')
        inventory_df.reset_index(inplace=True)
        inventory_df.rename(columns={'index': 'sku'}, inplace=True)
        if 'full_name' not in inventory_df.columns:
            inventory_df['full_name'] = inventory_df['sku']
        print(f"✓ Inventory DataFrame: {inventory_df.shape}")
        
        # Load sales data (limited for testing)
        sales_data = data_manager.load_sales_data_efficient(test_file, max_rows=10000)
        print(f"✓ Sales data loaded: {sales_data.shape}")
        
        # Test forecasting
        print("\n--- Testing forecasting ---")
        forecast_engine = AdvancedForecastEngine()
        
        # Get sample items with sales data
        sales_item_column = None
        for col in ['ItemRefFullName', 'SalesReceiptLineItemRefFullName', 'InvoiceLineItemRefFullName']:
            if col in sales_data.columns:
                sales_item_column = col
                break
        
        if sales_item_column:
            print(f"Using sales item column: {sales_item_column}")
            
            # Get items that have sales data
            items_with_sales = sales_data[sales_item_column].dropna().unique()
            print(f"Items with sales data: {len(items_with_sales)}")
            
            # Get inventory items that have sales data
            inventory_items = set(inventory_df['full_name'].tolist())
            sales_items = set(items_with_sales)
            matching_items = inventory_items.intersection(sales_items)
            print(f"Matching items: {len(matching_items)}")
            
            # Create a filtered inventory DataFrame with only items that have sales data
            filtered_inventory = inventory_df[inventory_df['full_name'].isin(matching_items)].copy()
            print(f"Filtered inventory DataFrame: {filtered_inventory.shape}")
            
            if len(filtered_inventory) > 0:
                # Test forecast with filtered inventory
                print("\n--- Testing forecast with filtered inventory ---")
                try:
                    forecast_result = forecast_engine.generate_forecast(
                        sales_data=sales_data,
                        items=filtered_inventory,
                        method=ForecastMethod.WEIGHTED_AVERAGE
                    )
                    print(f"Forecast result: {len(forecast_result)} items returned")
                    if forecast_result:
                        print(f"Sample forecast: {forecast_result[0]}")
                except Exception as e:
                    print(f"Error forecasting: {e}")
                    import traceback
                    traceback.print_exc()
            else:
                print("No items found with sales data")
        else:
            print("No item column found in sales data")
        
        # Test ABC classification
        print("\n--- Testing ABC classification ---")
        try:
            abc_result = forecast_engine.calculate_abc_classification(sales_data, inventory_df)
            print(f"ABC classification result: {len(abc_result)} items")
            if abc_result:
                print(f"Sample ABC item: {list(abc_result.items())[0]}")
        except Exception as e:
            print(f"Error in ABC classification: {e}")
            import traceback
            traceback.print_exc()
        
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_forecast_with_inventory() 