#!/usr/bin/env python3
"""
Test GUI with "All" vendors selected
"""

import pandas as pd
from data_manager import DataManager
from forecast_engine import AdvancedForecastEngine, ForecastMethod
import os

def test_gui_all_vendors():
    """Test forecasting with all vendors (like GUI 'All' selection)"""
    
    print("=== TESTING GUI ALL VENDORS ===")
    
    test_file = "../New folder/Gridv95.xlsm"
    print(f"File path: {test_file}")
    
    if not os.path.exists(test_file):
        print("File not found!")
        return
    
    try:
        # Load data like GUI does when "All" is selected
        print("\n--- Loading all data (GUI 'All' mode) ---")
        data_manager = DataManager()
        
        # Load all inventory data
        inventory_dict = data_manager.load_inventory_data_efficient(test_file)
        print(f"✓ All inventory loaded: {len(inventory_dict)} items")
        
        # Convert to DataFrame like GUI does
        inventory_df = pd.DataFrame.from_dict(inventory_dict, orient='index')
        inventory_df.reset_index(inplace=True)
        inventory_df.rename(columns={'index': 'sku'}, inplace=True)
        
        # Remove duplicate columns if they exist
        inventory_df = inventory_df.loc[:, ~inventory_df.columns.duplicated()]
        
        # Ensure we have a proper full_name column for the forecast engine
        if 'full_name' not in inventory_df.columns:
            inventory_df['full_name'] = inventory_df['sku']
        else:
            inventory_df['full_name'] = inventory_df['sku']
        
        print(f"✓ All inventory DataFrame: {inventory_df.shape}")
        print(f"✓ All inventory columns: {list(inventory_df.columns)}")
        
        # Load all sales data
        sales_data = data_manager.load_sales_data_efficient(test_file, max_rows=500000)
        print(f"✓ All sales data loaded: {len(sales_data)} records")
        
        # Get sales items
        sales_items_set = set()
        if 'SalesReceiptLineItemRefFullName' in sales_data.columns:
            sales_items_set = set(sales_data['SalesReceiptLineItemRefFullName'].dropna().unique())
        
        # Check how many items have sales data
        inventory_items_set = set(inventory_df['full_name'].unique())
        items_with_sales = inventory_items_set.intersection(sales_items_set)
        print(f"✓ Items with sales data: {len(items_with_sales)} out of {len(inventory_items_set)}")
        
        # Test forecasting with all items
        print("\n--- Testing forecasting with all items ---")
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
            
            # Show breakdown by vendor
            print("\n--- Results by vendor ---")
            vendor_counts = {}
            for result in results:
                # Find the vendor for this item
                item_row = inventory_df[inventory_df['full_name'] == result.item_name]
                if not item_row.empty:
                    vendor = item_row.iloc[0]['vendor']
                    vendor_counts[vendor] = vendor_counts.get(vendor, 0) + 1
            
            for vendor, count in sorted(vendor_counts.items(), key=lambda x: x[1], reverse=True)[:10]:
                print(f"  {vendor}: {count} items")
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
    test_gui_all_vendors() 