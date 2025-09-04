#!/usr/bin/env python3
"""
Script to check the InventoryItem sheet and its columns
"""

import pandas as pd
from pathlib import Path

def check_inventory():
    """Check InventoryItem sheet"""
    try:
        gridv95_path = Path("../New folder/Gridv95.xlsm")
        
        if not gridv95_path.exists():
            print(f"File not found: {gridv95_path}")
            return
        
        print(f"Checking InventoryItem sheet in: {gridv95_path}")
        
        # Check if InventoryItem sheet exists
        try:
            inv_data = pd.read_excel(gridv95_path, sheet_name='InventoryItem', nrows=5)
            print(f"\n✓ InventoryItem sheet found")
            print(f"Columns ({len(inv_data.columns)}):")
            for i, col in enumerate(inv_data.columns, 1):
                print(f"  {i:2d}. {col}")
            print(f"\nShape: {inv_data.shape}")
            print("\nSample data:")
            print(inv_data.head(2).to_string())
            
            # Check for expected columns
            expected_cols = ['Name', 'FullName', 'PrefVendorRefFullName', 'QuantityOnHand', 
                           'QuantityOnOrder', 'QuantityOnSalesOrder', 'ReorderPoint', 'Maximum',
                           'CustomFieldMinLot', 'CustomFieldRoundTo', 'PurchaseCost', 'AverageCost',
                           'PurchaseDesc', 'IsActive']
            
            print(f"\nExpected columns check:")
            for col in expected_cols:
                if col in inv_data.columns:
                    print(f"  ✓ {col}")
                else:
                    print(f"  ✗ {col} (missing)")
                    
        except Exception as e:
            print(f"✗ InventoryItem sheet not found or error: {e}")
            
            # List all sheets to help identify inventory-related sheets
            workbook = pd.ExcelFile(gridv95_path)
            inventory_sheets = [sheet for sheet in workbook.sheet_names if 'inventory' in sheet.lower() or 'item' in sheet.lower()]
            print(f"\nInventory-related sheets found:")
            for sheet in inventory_sheets:
                print(f"  - {sheet}")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_inventory() 