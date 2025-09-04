#!/usr/bin/env python3
"""
Test forecasting using VBA approach and column names
"""

import pandas as pd
from data_manager import DataManager
from forecast_engine import AdvancedForecastEngine, ForecastMethod
import os

def test_vba_approach():
    """Test forecasting using VBA-style column mapping"""
    
    print("=== TESTING VBA APPROACH ===")
    
    test_file = "../New folder/Gridv95.xlsm"
    print(f"File path: {test_file}")
    
    if not os.path.exists(test_file):
        print("File not found!")
        return
    
    try:
        # Load data using VBA-style approach
        print("\n--- Loading data with VBA column mapping ---")
        data_manager = DataManager()
        
        # Load inventory data
        inventory_dict = data_manager.load_inventory_data_efficient(test_file)
        print(f"✓ Inventory loaded: {len(inventory_dict)} items")
        
        # Convert to DataFrame like VBA does
        inventory_df = pd.DataFrame.from_dict(inventory_dict, orient='index')
        inventory_df.reset_index(inplace=True)
        inventory_df.rename(columns={'index': 'sku'}, inplace=True)
        
        # Ensure full_name column exists (like VBA does)
        if 'full_name' not in inventory_df.columns:
            inventory_df['full_name'] = inventory_df['sku']
        else:
            inventory_df['full_name'] = inventory_df['sku']
        
        print(f"✓ Inventory DataFrame: {inventory_df.shape}")
        print(f"✓ Inventory columns: {list(inventory_df.columns)}")
        
        # Load sales data
        sales_data = data_manager.load_sales_data_efficient(test_file, max_rows=500000)
        print(f"✓ Sales data loaded: {len(sales_data)} records")
        
        # Get sales items
        sales_items_set = set()
        if 'SalesReceiptLineItemRefFullName' in sales_data.columns:
            sales_items_set = set(sales_data['SalesReceiptLineItemRefFullName'].dropna().unique())
        
        # Test with specific vendor (like VBA does)
        print("\n--- Testing with specific vendor ---")
        
        # Get unique vendors and show counts
        vendors = inventory_df['vendor'].value_counts()
        print(f"Vendor counts:")
        for vendor, count in vendors.head(10).items():
            print(f"  {vendor}: {count} items")
        
        # Find vendor with most sales data
        print("\n--- Finding vendor with most sales data ---")
        vendor_sales_counts = {}
        for vendor in vendors.index:
            if vendor and vendor != '' and str(vendor) != 'nan':
                vendor_items = inventory_df[inventory_df['vendor'] == vendor]['full_name'].unique()
                vendor_sales_matches = set(vendor_items).intersection(sales_items_set)
                vendor_sales_counts[vendor] = len(vendor_sales_matches)
                print(f"  {vendor}: {len(vendor_items)} inventory items, {len(vendor_sales_matches)} with sales")
        
        # Find best vendor
        best_vendor = max(vendor_sales_counts.items(), key=lambda x: x[1])
        print(f"\nBest vendor: {best_vendor[0]} with {best_vendor[1]} items with sales data")
        
        if best_vendor[1] > 0:
            test_vendor = best_vendor[0]
            print(f"Testing with vendor: {test_vendor}")
            
            # Filter inventory by vendor (like VBA does)
            vendor_inventory = inventory_df[inventory_df['vendor'] == test_vendor].copy()
            print(f"✓ Vendor inventory: {len(vendor_inventory)} items")
            
            # Show sample items
            print(f"✓ Sample items: {vendor_inventory['full_name'].head(3).tolist()}")
            
            # Test forecasting
            print("\n--- Testing forecasting ---")
            forecast_engine = AdvancedForecastEngine()
            forecast_engine.forecast_period = 30
            
            results = forecast_engine.generate_forecast(
                sales_data=sales_data,
                items=vendor_inventory,
                method=ForecastMethod.WEIGHTED_AVERAGE
            )
            
            print(f"✓ Forecast results: {len(results)} items")
            
            if results:
                print(f"✓ Sample result: {results[0].item_name}")
                print(f"✓ Sample forecast: {results[0].quantities[:3]}...")
                print(f"✓ Sample ABC class: {results[0].abc_class}")
            else:
                print("❌ No forecast results generated")
        else:
            print("❌ No vendors have sales data")
        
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
    test_vba_approach() 