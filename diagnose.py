#!/usr/bin/env python3
"""
Diagnostic script to identify loading issues
"""

import pandas as pd
from pathlib import Path
import time

def diagnose_loading():
    """Diagnose the loading process step by step"""
    try:
        print("🔍 Starting diagnosis...")
        
        # Step 1: Check file exists
        gridv95_path = Path("../New folder/Gridv95.xlsm")
        print(f"Step 1: Checking file exists...")
        if gridv95_path.exists():
            print(f"✅ File exists: {gridv95_path}")
            print(f"📏 Size: {gridv95_path.stat().st_size / (1024*1024):.1f} MB")
        else:
            print(f"❌ File not found: {gridv95_path}")
            return
        
        # Step 2: Try to open Excel file
        print(f"\nStep 2: Testing Excel file access...")
        try:
            import openpyxl
            workbook = openpyxl.load_workbook(gridv95_path, read_only=True)
            print(f"✅ Excel file opened successfully")
            print(f"📋 Sheets found: {len(workbook.sheetnames)}")
            workbook.close()
        except Exception as e:
            print(f"❌ Error opening Excel file: {e}")
            return
        
        # Step 3: Test reading SalesReceiptLine sheet
        print(f"\nStep 3: Testing SalesReceiptLine sheet...")
        try:
            start_time = time.time()
            sr_data = pd.read_excel(gridv95_path, sheet_name='SalesReceiptLine', nrows=10)
            end_time = time.time()
            print(f"✅ SalesReceiptLine loaded in {end_time - start_time:.2f} seconds")
            print(f"📊 Shape: {sr_data.shape}")
            print(f"📋 Columns: {list(sr_data.columns)}")
        except Exception as e:
            print(f"❌ Error reading SalesReceiptLine: {e}")
            return
        
        # Step 4: Test reading InvoiceLine sheet
        print(f"\nStep 4: Testing InvoiceLine sheet...")
        try:
            start_time = time.time()
            inv_data = pd.read_excel(gridv95_path, sheet_name='InvoiceLine', nrows=10)
            end_time = time.time()
            print(f"✅ InvoiceLine loaded in {end_time - start_time:.2f} seconds")
            print(f"📊 Shape: {inv_data.shape}")
            print(f"📋 Columns: {list(inv_data.columns)}")
        except Exception as e:
            print(f"❌ Error reading InvoiceLine: {e}")
            return
        
        # Step 5: Test reading InventoryItem sheet
        print(f"\nStep 5: Testing InventoryItem sheet...")
        try:
            start_time = time.time()
            inv_item_data = pd.read_excel(gridv95_path, sheet_name='InventoryItem', nrows=10)
            end_time = time.time()
            print(f"✅ InventoryItem loaded in {end_time - start_time:.2f} seconds")
            print(f"📊 Shape: {inv_item_data.shape}")
            print(f"📋 Columns: {list(inv_item_data.columns)}")
        except Exception as e:
            print(f"❌ Error reading InventoryItem: {e}")
            return
        
        print(f"\n✅ All diagnostic tests passed!")
        print(f"💡 The issue might be in the data processing logic, not file access")
        
    except Exception as e:
        print(f"❌ Diagnostic failed: {e}")

if __name__ == "__main__":
    diagnose_loading() 