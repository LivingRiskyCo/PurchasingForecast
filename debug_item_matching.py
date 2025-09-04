#!/usr/bin/env python3
"""
Debug item matching between inventory and sales data
"""

import pandas as pd
from data_manager import DataManager
import os

def debug_item_matching():
    """Debug item name matching between inventory and sales"""
    
    print("=== DEBUGGING ITEM MATCHING ===")
    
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
        
        # Load sales data (limited for testing)
        sales_data = data_manager.load_sales_data_efficient(test_file, max_rows=10000)
        print(f"✓ Sales data loaded: {sales_data.shape}")
        
        # Check item columns
        print("\n--- Item columns in sales data ---")
        item_columns = [col for col in sales_data.columns if 'item' in col.lower() or 'name' in col.lower()]
        print(f"Item columns: {item_columns}")
        
        # Check sales item column
        sales_item_column = None
        for col in ['ItemRefFullName', 'SalesReceiptLineItemRefFullName', 'InvoiceLineItemRefFullName']:
            if col in sales_data.columns:
                sales_item_column = col
                break
        
        if sales_item_column:
            print(f"\nUsing sales item column: {sales_item_column}")
            
            # Get sample items from both datasets
            print("\n--- Sample inventory items ---")
            sample_inventory = inventory_df['full_name'].head(10).tolist()
            for i, item in enumerate(sample_inventory):
                print(f"  {i+1}. {item}")
            
            print("\n--- Sample sales items ---")
            sample_sales = sales_data[sales_item_column].dropna().unique()[:10]
            for i, item in enumerate(sample_sales):
                print(f"  {i+1}. {item}")
            
            # Check for exact matches
            print("\n--- Checking for exact matches ---")
            inventory_items = set(inventory_df['full_name'].tolist())
            sales_items = set(sales_data[sales_item_column].dropna().unique())
            
            exact_matches = inventory_items.intersection(sales_items)
            print(f"Exact matches: {len(exact_matches)}")
            
            if exact_matches:
                print("Sample exact matches:")
                for item in list(exact_matches)[:5]:
                    print(f"  - {item}")
            else:
                print("No exact matches found!")
                
                # Check for partial matches
                print("\n--- Checking for partial matches ---")
                partial_matches = []
                for inv_item in sample_inventory:
                    for sales_item in sample_sales:
                        if inv_item in str(sales_item) or str(sales_item) in inv_item:
                            partial_matches.append((inv_item, sales_item))
                
                if partial_matches:
                    print("Sample partial matches:")
                    for inv_item, sales_item in partial_matches[:5]:
                        print(f"  Inventory: {inv_item} | Sales: {sales_item}")
                else:
                    print("No partial matches found either!")
        
        else:
            print("No item column found in sales data")
        
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_item_matching() 