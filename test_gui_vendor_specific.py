#!/usr/bin/env python3
"""
Test GUI vendor-specific forecasting (exact GUI logic)
"""

import pandas as pd
from data_manager import DataManager
from forecast_engine import AdvancedForecastEngine, ForecastMethod
import os

def test_gui_vendor_specific():
    """Test forecasting with specific vendor (exact GUI logic)"""
    
    print("=== TESTING GUI VENDOR-SPECIFIC ===")
    
    test_file = "../New folder/Gridv95.xlsm"
    print(f"File path: {test_file}")
    
    if not os.path.exists(test_file):
        print("File not found!")
        return
    
    try:
        # Mimic exact GUI logic for vendor-specific loading
        print("\n--- Loading vendor-specific data (GUI logic) ---")
        data_manager = DataManager()
        selected_vendor = "A Plus One (ACH Payment)"
        
        # Load vendor-specific data (exact GUI logic)
        sales_data = data_manager.load_sales_data_by_vendor(test_file, selected_vendor, max_rows=20000)
        inventory_dict = data_manager.load_inventory_data_by_vendor(test_file, selected_vendor)
        
        print(f"✓ Sales data loaded: {len(sales_data)} records")
        print(f"✓ Inventory dict loaded: {len(inventory_dict)} items")
        
        # Convert dictionary to DataFrame (exact GUI logic)
        inventory_df = pd.DataFrame.from_dict(inventory_dict, orient='index')
        inventory_df.reset_index(inplace=True)
        inventory_df.rename(columns={'index': 'sku'}, inplace=True)
        
        # Remove duplicate columns if they exist (exact GUI logic)
        inventory_df = inventory_df.loc[:, ~inventory_df.columns.duplicated()]
        
        # Ensure we have a proper full_name column (exact GUI logic)
        if 'full_name' not in inventory_df.columns:
            inventory_df['full_name'] = inventory_df['sku']
        else:
            inventory_df['full_name'] = inventory_df['sku']
        
        print(f"✓ Inventory DataFrame: {inventory_df.shape}")
        print(f"✓ Inventory columns: {list(inventory_df.columns)}")
        
        # Check for sales data
        if len(sales_data) == 0:
            print("❌ No sales data found for vendor")
            return
        
        # Generate forecast (exact GUI logic)
        print("\n--- Testing forecasting (GUI logic) ---")
        forecast_engine = AdvancedForecastEngine()
        forecast_engine.forecast_period = 30
        
        method = ForecastMethod.WEIGHTED_AVERAGE
        
        results = forecast_engine.generate_forecast(
            sales_data=sales_data,
            items=inventory_df,
            method=method
        )
        
        print(f"✓ Forecast results: {len(results)} items")
        
        if results:
            print(f"✓ Sample result: {results[0].item_name}")
            print(f"✓ Sample forecast: {results[0].quantities[:3]}...")
            print(f"✓ Sample ABC class: {results[0].abc_class}")
        else:
            print("❌ No forecast results generated")
        
        # Test ABC classification
        print("\n--- Testing ABC classification ---")
        abc_results = forecast_engine.calculate_abc_classification(sales_data, inventory_df)
        print(f"✓ ABC classification: {len(abc_results)} items")
        
        if abc_results:
            sample_item = list(abc_results.items())[0]
            print(f"✓ Sample ABC item: {sample_item}")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_gui_vendor_specific() 