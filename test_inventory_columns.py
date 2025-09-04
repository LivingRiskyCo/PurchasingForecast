#!/usr/bin/env python3
"""
Test script to check inventory data columns
"""

import pandas as pd
from data_manager import DataManager

def test_inventory_columns():
    """Test what columns are in the inventory data"""
    
    data_manager = DataManager()
    test_file = "Gridv95.xlsm"
    
    print("=== INVENTORY COLUMNS TEST ===")
    print(f"Testing file: {test_file}")
    
    try:
        # Load inventory data
        inventory_dict = data_manager.load_inventory_data_efficient(test_file)
        print(f"Inventory dict type: {type(inventory_dict)}")
        print(f"Inventory dict keys (first 5): {list(inventory_dict.keys())[:5]}")
        
        # Convert to DataFrame
        inventory_df = pd.DataFrame.from_dict(inventory_dict, orient='index')
        inventory_df.reset_index(inplace=True)
        inventory_df.rename(columns={'index': 'sku'}, inplace=True)
        
        print(f"\nDataFrame shape: {inventory_df.shape}")
        print(f"DataFrame columns: {list(inventory_df.columns)}")
        print(f"DataFrame head:")
        print(inventory_df.head())
        
        # Check for specific columns
        key_columns = ['sku', 'full_name', 'purchase_cost', 'average_cost']
        for col in key_columns:
            if col in inventory_df.columns:
                print(f"\n{col} column exists:")
                print(f"  Type: {inventory_df[col].dtype}")
                print(f"  Sample values: {inventory_df[col].head().tolist()}")
            else:
                print(f"\n{col} column NOT found")
        
        # Check for any columns containing 'cost'
        cost_columns = [col for col in inventory_df.columns if 'cost' in col.lower()]
        print(f"\nColumns containing 'cost': {cost_columns}")
        
        # Check for any columns containing 'name'
        name_columns = [col for col in inventory_df.columns if 'name' in col.lower()]
        print(f"Columns containing 'name': {name_columns}")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_inventory_columns() 