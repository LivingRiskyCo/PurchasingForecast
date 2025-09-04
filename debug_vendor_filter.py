#!/usr/bin/env python3
"""
Debug vendor filtering issue
"""

import pandas as pd
from data_manager import DataManager
import os

def debug_vendor_filter():
    """Debug vendor filtering issue"""
    
    print("=== DEBUGGING VENDOR FILTER ===")
    
    test_file = "../New folder/Gridv95.xlsm"
    print(f"File path: {test_file}")
    
    if not os.path.exists(test_file):
        print("File not found!")
        return
    
    try:
        # Load inventory data directly
        print("\n--- Loading inventory data directly ---")
        inv_data = pd.read_excel(test_file, sheet_name='InventoryItem')
        print(f"✓ Raw inventory data: {len(inv_data)} items")
        
        # Check vendor column
        print("\n--- Checking vendor column ---")
        if 'PrefVendorRefFullName' in inv_data.columns:
            vendors = inv_data['PrefVendorRefFullName'].value_counts()
            print(f"✓ Vendor counts:")
            for vendor, count in vendors.head(10).items():
                print(f"  '{vendor}': {count} items")
        
        # Test specific vendor filtering
        test_vendor = "A Plus One (ACH Payment)"
        print(f"\n--- Testing vendor filter for '{test_vendor}' ---")
        
        # Filter by exact match
        exact_match = inv_data[inv_data['PrefVendorRefFullName'] == test_vendor]
        print(f"✓ Exact match: {len(exact_match)} items")
        
        # Check for partial matches
        partial_matches = inv_data[inv_data['PrefVendorRefFullName'].str.contains('A Plus One', na=False)]
        print(f"✓ Partial matches (contains 'A Plus One'): {len(partial_matches)} items")
        
        # Show sample vendor names
        print(f"\n--- Sample vendor names ---")
        sample_vendors = inv_data['PrefVendorRefFullName'].dropna().unique()[:10]
        for vendor in sample_vendors:
            print(f"  '{vendor}'")
        
        # Test data manager methods
        print(f"\n--- Testing DataManager methods ---")
        data_manager = DataManager()
        
        # Test inventory loading
        inventory_dict = data_manager.load_inventory_data_by_vendor(test_file, test_vendor)
        print(f"✓ DataManager inventory for '{test_vendor}': {len(inventory_dict)} items")
        
        # Test sales loading
        sales_data = data_manager.load_sales_data_by_vendor(test_file, test_vendor, max_rows=20000)
        print(f"✓ DataManager sales for '{test_vendor}': {len(sales_data)} records")
        
        if len(inventory_dict) > 0:
            print(f"✓ Sample inventory items:")
            for i, (item_name, item_data) in enumerate(list(inventory_dict.items())[:3]):
                print(f"  {item_name}: {item_data['vendor']}")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_vendor_filter() 