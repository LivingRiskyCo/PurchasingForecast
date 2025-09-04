#!/usr/bin/env python3
"""
Test inventory data loading from InventoryItem sheet
"""

import pandas as pd
from data_manager import DataManager
import os

def test_inventory_loading():
    """Test inventory data loading"""
    
    print("=== TESTING INVENTORY LOADING ===")
    
    test_file = "../New folder/Gridv95.xlsm"
    print(f"File path: {test_file}")
    print(f"File exists: {os.path.exists(test_file)}")
    
    if not os.path.exists(test_file):
        print("File not found!")
        return
    
    try:
        # Test direct Excel reading
        print("\n--- Testing direct Excel reading ---")
        inv_data = pd.read_excel(test_file, sheet_name='InventoryItem', nrows=10)
        print(f"✓ InventoryItem sheet loaded: {inv_data.shape}")
        print(f"Columns: {list(inv_data.columns)}")
        
        # Check for key columns
        key_columns = ['FullName', 'QuantityOnHand', 'PurchaseCost', 'IsActive']
        for col in key_columns:
            if col in inv_data.columns:
                print(f"✓ {col} column exists")
            else:
                print(f"✗ {col} column missing")
        
        # Test data manager loading
        print("\n--- Testing DataManager loading ---")
        data_manager = DataManager()
        inventory_dict = data_manager.load_inventory_data_efficient(test_file)
        print(f"✓ Inventory dict loaded: {len(inventory_dict)} items")
        
        if inventory_dict:
            # Show first item as example
            first_item = list(inventory_dict.values())[0]
            print(f"Sample item: {first_item}")
            
            # Check for required fields
            required_fields = ['full_name', 'purchase_cost', 'is_active', 'qty_on_hand']
            for field in required_fields:
                if field in first_item:
                    print(f"✓ {field} field exists")
                else:
                    print(f"✗ {field} field missing")
        
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_inventory_loading() 