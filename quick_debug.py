#!/usr/bin/env python3
"""
Quick debug script to identify core issues without loading large files
"""

import pandas as pd
import numpy as np
from data_manager import DataManager
import os

def quick_debug():
    """Quick debug to identify core issues"""
    
    print("=== QUICK DEBUG ===")
    
    # 1. Check file existence
    test_file = "../New folder/Gridv95.xlsm"
    print(f"File path: {test_file}")
    print(f"File exists: {os.path.exists(test_file)}")
    print(f"File size: {os.path.getsize(test_file) / (1024*1024):.1f} MB" if os.path.exists(test_file) else "File not found")
    
    # 2. Test data manager initialization
    print("\n=== TESTING DATA MANAGER ===")
    try:
        data_manager = DataManager()
        print("✓ DataManager initialized successfully")
    except Exception as e:
        print(f"✗ DataManager initialization failed: {e}")
        return
    
    # 3. Test Excel file reading with limited rows
    print("\n=== TESTING EXCEL READING ===")
    try:
        # Try to read just the first few rows to check structure
        print("Testing SalesReceiptLine sheet...")
        sr_data = pd.read_excel(test_file, sheet_name='SalesReceiptLine', nrows=10)
        print(f"✓ SalesReceiptLine loaded: {sr_data.shape}")
        print(f"Columns: {list(sr_data.columns)}")
        
        print("\nTesting InvoiceLine sheet...")
        inv_data = pd.read_excel(test_file, sheet_name='InvoiceLine', nrows=10)
        print(f"✓ InvoiceLine loaded: {inv_data.shape}")
        print(f"Columns: {list(inv_data.columns)}")
        
        print("\nTesting Item sheet...")
        item_data = pd.read_excel(test_file, sheet_name='Item', nrows=10)
        print(f"✓ Item loaded: {item_data.shape}")
        print(f"Columns: {list(item_data.columns)}")
        
    except Exception as e:
        print(f"✗ Excel reading failed: {e}")
        return
    
    # 4. Test inventory data loading with limited rows
    print("\n=== TESTING INVENTORY LOADING ===")
    try:
        # Test the inventory loading method with limited rows
        inventory_dict = data_manager.load_inventory_data_efficient(test_file)
        print(f"✓ Inventory dict loaded: {len(inventory_dict)} items")
        
        # Test DataFrame conversion
        inventory_df = pd.DataFrame.from_dict(inventory_dict, orient='index')
        inventory_df.reset_index(inplace=True)
        inventory_df.rename(columns={'index': 'sku'}, inplace=True)
        print(f"✓ Inventory DataFrame created: {inventory_df.shape}")
        print(f"DataFrame columns: {list(inventory_df.columns)}")
        
        # Check for key columns
        key_columns = ['sku', 'full_name', 'purchase_cost', 'is_active']
        for col in key_columns:
            if col in inventory_df.columns:
                print(f"✓ {col} column exists")
            else:
                print(f"✗ {col} column missing")
        
    except Exception as e:
        print(f"✗ Inventory loading failed: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # 5. Test sales data loading with limited rows
    print("\n=== TESTING SALES LOADING ===")
    try:
        # Test with limited rows first
        sales_data = data_manager.load_sales_data_efficient(test_file, max_rows=1000)
        print(f"✓ Sales data loaded (limited): {sales_data.shape}")
        print(f"Sales columns: {list(sales_data.columns)}")
        
        # Check for item columns
        item_columns = [col for col in sales_data.columns if 'item' in col.lower() or 'name' in col.lower()]
        print(f"Item columns found: {item_columns}")
        
        # Check for amount columns
        amount_columns = [col for col in sales_data.columns if 'amount' in col.lower() or 'total' in col.lower()]
        print(f"Amount columns found: {amount_columns}")
        
    except Exception as e:
        print(f"✗ Sales loading failed: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # 6. Test item matching
    print("\n=== TESTING ITEM MATCHING ===")
    try:
        # Get sample items from inventory
        sample_inventory_items = inventory_df['sku'].head(5).tolist()
        print(f"Sample inventory items: {sample_inventory_items}")
        
        # Find item column in sales data
        sales_item_column = None
        for col in ['ItemRefFullName', 'SalesReceiptLineItemRefFullName', 'InvoiceLineItemRefFullName']:
            if col in sales_data.columns:
                sales_item_column = col
                break
        
        if sales_item_column:
            print(f"Using sales item column: {sales_item_column}")
            
            # Check if sample items exist in sales data
            for item in sample_inventory_items:
                item_sales = sales_data[sales_data[sales_item_column] == item]
                print(f"  {item}: {len(item_sales)} sales records")
        else:
            print("✗ No item column found in sales data")
            
    except Exception as e:
        print(f"✗ Item matching test failed: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n=== QUICK DEBUG COMPLETE ===")

if __name__ == "__main__":
    quick_debug() 