#!/usr/bin/env python3
"""
Test fixed vendor-specific forecasting
"""

import pandas as pd
from data_manager import DataManager
from forecast_engine import AdvancedForecastEngine, ForecastMethod
import os

def test_fixed_vendor_forecast():
    """Test vendor-specific forecasting with full sales data"""
    
    print("=== TESTING FIXED VENDOR FORECAST ===")
    
    test_file = "../New folder/Gridv95.xlsm"
    print(f"File path: {test_file}")
    
    if not os.path.exists(test_file):
        print("File not found!")
        return
    
    try:
        data_manager = DataManager()
        selected_vendor = "A Plus One (ACH Payment)"
        
        # Load full sales data (like the fix)
        print("\n--- Loading full sales data (FIX) ---")
        sales_data = data_manager.load_sales_data_efficient(test_file, max_rows=500000)
        print(f"✓ Full sales data: {len(sales_data)} records")
        
        # Load vendor-specific inventory
        print("\n--- Loading vendor-specific inventory ---")
        inventory_dict = data_manager.load_inventory_data_by_vendor(test_file, selected_vendor)
        print(f"✓ Vendor inventory: {len(inventory_dict)} items")
        
        # Convert to DataFrame (GUI logic)
        inventory_df = pd.DataFrame.from_dict(inventory_dict, orient='index')
        inventory_df.reset_index(inplace=True)
        inventory_df.rename(columns={'index': 'sku'}, inplace=True)
        inventory_df = inventory_df.loc[:, ~inventory_df.columns.duplicated()]
        if 'full_name' not in inventory_df.columns:
            inventory_df['full_name'] = inventory_df['sku']
        else:
            inventory_df['full_name'] = inventory_df['sku']
        
        print(f"✓ Inventory DataFrame: {inventory_df.shape}")
        
        # Test forecasting with full sales data but vendor-specific inventory
        print("\n--- Testing forecasting with FIX ---")
        forecast_engine = AdvancedForecastEngine()
        forecast_engine.forecast_period = 30
        
        results = forecast_engine.generate_forecast(
            sales_data=sales_data,
            items=inventory_df,
            method=ForecastMethod.WEIGHTED_AVERAGE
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
    test_fixed_vendor_forecast() 