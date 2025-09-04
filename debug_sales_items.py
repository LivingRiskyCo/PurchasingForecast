#!/usr/bin/env python3
"""
Debug sales items vs inventory items
"""

import pandas as pd
from data_manager import DataManager
import os

def debug_sales_items():
    """Debug what items are in sales data vs inventory"""
    
    print("=== DEBUGGING SALES ITEMS ===")
    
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
        inventory_df = pd.DataFrame.from_dict(inventory_dict, orient='index')
        inventory_df.reset_index(inplace=True)
        inventory_df.rename(columns={'index': 'sku'}, inplace=True)
        if 'full_name' not in inventory_df.columns:
            inventory_df['full_name'] = inventory_df['sku']
        else:
            inventory_df['full_name'] = inventory_df['sku']
        
        print(f"✓ Inventory: {len(inventory_df)} items")
        
        # Load sales data
        sales_data = data_manager.load_sales_data_efficient(test_file, max_rows=500000)
        print(f"✓ Sales: {len(sales_data)} records")
        
        # Check item columns in sales data
        print("\n--- Sales data item columns ---")
        item_columns = [col for col in sales_data.columns if 'item' in col.lower() or 'name' in col.lower()]
        print(f"Item columns: {item_columns}")
        
        # Check what items are in sales data
        print("\n--- Items in sales data ---")
        if 'SalesReceiptLineItemRefFullName' in sales_data.columns:
            sales_items = sales_data['SalesReceiptLineItemRefFullName'].dropna().unique()
            print(f"Sales items (SalesReceiptLine): {len(sales_items)} unique items")
            print(f"Sample sales items: {sales_items[:5].tolist()}")
        
        if 'InvoiceLineItemRefFullName' in sales_data.columns:
            invoice_items = sales_data['InvoiceLineItemRefFullName'].dropna().unique()
            print(f"Invoice items (InvoiceLine): {len(invoice_items)} unique items")
            print(f"Sample invoice items: {invoice_items[:5].tolist()}")
        
        # Check inventory items
        print("\n--- Items in inventory ---")
        inventory_items = inventory_df['full_name'].unique()
        print(f"Inventory items: {len(inventory_items)} unique items")
        print(f"Sample inventory items: {inventory_items[:5].tolist()}")
        
        # Check for matches
        print("\n--- Checking for matches ---")
        if 'SalesReceiptLineItemRefFullName' in sales_data.columns:
            sales_items_set = set(sales_data['SalesReceiptLineItemRefFullName'].dropna().unique())
            inventory_items_set = set(inventory_items)
            matches = sales_items_set.intersection(inventory_items_set)
            print(f"Matches between sales and inventory: {len(matches)} items")
            print(f"Sample matches: {list(matches)[:5]}")
        
        # Check vendor-specific items
        print("\n--- Vendor-specific items ---")
        test_vendor = "Avery Dennison Corp"
        vendor_items = inventory_df[inventory_df['vendor'] == test_vendor]['full_name'].unique()
        print(f"Vendor '{test_vendor}' items: {len(vendor_items)} items")
        print(f"Sample vendor items: {vendor_items[:5].tolist()}")
        
        # Check if vendor items are in sales
        if 'SalesReceiptLineItemRefFullName' in sales_data.columns:
            vendor_sales_matches = set(vendor_items).intersection(sales_items_set)
            print(f"Vendor items in sales: {len(vendor_sales_matches)} items")
            print(f"Sample vendor sales matches: {list(vendor_sales_matches)[:5]}")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_sales_items() 