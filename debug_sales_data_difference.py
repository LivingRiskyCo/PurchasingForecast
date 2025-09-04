#!/usr/bin/env python3
"""
Debug sales data differences
"""

import pandas as pd
from data_manager import DataManager
import os

def debug_sales_data_difference():
    """Debug differences between vendor-specific and full sales data"""
    
    print("=== DEBUGGING SALES DATA DIFFERENCES ===")
    
    test_file = "../New folder/Gridv95.xlsm"
    print(f"File path: {test_file}")
    
    if not os.path.exists(test_file):
        print("File not found!")
        return
    
    try:
        data_manager = DataManager()
        selected_vendor = "A Plus One (ACH Payment)"
        
        # Load full sales data
        print("\n--- Loading full sales data ---")
        full_sales_data = data_manager.load_sales_data_efficient(test_file, max_rows=500000)
        print(f"✓ Full sales data: {len(full_sales_data)} records")
        
        # Load vendor-specific sales data
        print("\n--- Loading vendor-specific sales data ---")
        vendor_sales_data = data_manager.load_sales_data_by_vendor(test_file, selected_vendor, max_rows=20000)
        print(f"✓ Vendor sales data: {len(vendor_sales_data)} records")
        
        # Compare item columns
        print("\n--- Comparing item columns ---")
        full_item_columns = [col for col in full_sales_data.columns if 'item' in col.lower() or 'name' in col.lower()]
        vendor_item_columns = [col for col in vendor_sales_data.columns if 'item' in col.lower() or 'name' in col.lower()]
        
        print(f"✓ Full sales item columns: {full_item_columns}")
        print(f"✓ Vendor sales item columns: {vendor_item_columns}")
        
        # Check specific item columns
        print("\n--- Checking specific item columns ---")
        if 'SalesReceiptLineItemRefFullName' in full_sales_data.columns:
            full_items = full_sales_data['SalesReceiptLineItemRefFullName'].dropna().unique()
            print(f"✓ Full sales unique items: {len(full_items)}")
            print(f"✓ Sample full items: {full_items[:5].tolist()}")
        
        if 'SalesReceiptLineItemRefFullName' in vendor_sales_data.columns:
            vendor_items = vendor_sales_data['SalesReceiptLineItemRefFullName'].dropna().unique()
            print(f"✓ Vendor sales unique items: {len(vendor_items)}")
            print(f"✓ Sample vendor items: {vendor_items[:5].tolist()}")
        
        # Check for vendor items in full data
        print("\n--- Checking vendor items in full data ---")
        if 'SalesReceiptLineItemRefFullName' in full_sales_data.columns and 'SalesReceiptLineItemRefFullName' in vendor_sales_data.columns:
            vendor_items_set = set(vendor_items)
            full_items_set = set(full_items)
            
            # Find vendor items that are in full data
            vendor_in_full = vendor_items_set.intersection(full_items_set)
            print(f"✓ Vendor items found in full data: {len(vendor_in_full)}")
            
            # Find vendor items that are NOT in full data
            vendor_not_in_full = vendor_items_set - full_items_set
            print(f"✓ Vendor items NOT in full data: {len(vendor_not_in_full)}")
            if vendor_not_in_full:
                print(f"✓ Sample missing items: {list(vendor_not_in_full)[:5]}")
        
        # Check data structure differences
        print("\n--- Checking data structure ---")
        print(f"✓ Full sales columns: {len(full_sales_data.columns)}")
        print(f"✓ Vendor sales columns: {len(vendor_sales_data.columns)}")
        
        # Check for missing columns in vendor data
        missing_columns = set(full_sales_data.columns) - set(vendor_sales_data.columns)
        if missing_columns:
            print(f"✓ Missing columns in vendor data: {len(missing_columns)}")
            print(f"✓ Sample missing columns: {list(missing_columns)[:5]}")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_sales_data_difference() 