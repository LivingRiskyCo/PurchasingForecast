#!/usr/bin/env python3
"""
Check Excel file structure to identify correct sheet names
"""

import pandas as pd
import openpyxl
import os

def check_excel_structure():
    """Check the actual Excel file structure"""
    
    test_file = "../New folder/Gridv95.xlsm"
    
    print("=== EXCEL STRUCTURE CHECK ===")
    print(f"File: {test_file}")
    print(f"Exists: {os.path.exists(test_file)}")
    
    if not os.path.exists(test_file):
        print("File not found!")
        return
    
    try:
        # Get all sheet names
        workbook = openpyxl.load_workbook(test_file, read_only=True)
        sheet_names = workbook.sheetnames
        print(f"\nAvailable sheets: {sheet_names}")
        
        # Check each sheet for structure
        for sheet_name in sheet_names:
            print(f"\n--- Sheet: {sheet_name} ---")
            try:
                # Read first few rows to check structure
                df = pd.read_excel(test_file, sheet_name=sheet_name, nrows=5)
                print(f"Shape: {df.shape}")
                print(f"Columns (first 10): {list(df.columns)[:10]}")
                
                # Look for key columns
                item_cols = [col for col in df.columns if 'item' in col.lower() or 'name' in col.lower()]
                if item_cols:
                    print(f"Item columns: {item_cols}")
                
                amount_cols = [col for col in df.columns if 'amount' in col.lower() or 'total' in col.lower()]
                if amount_cols:
                    print(f"Amount columns: {amount_cols}")
                
                quantity_cols = [col for col in df.columns if 'quantity' in col.lower() or 'qty' in col.lower()]
                if quantity_cols:
                    print(f"Quantity columns: {quantity_cols}")
                
            except Exception as e:
                print(f"Error reading sheet: {e}")
        
        workbook.close()
        
    except Exception as e:
        print(f"Error opening workbook: {e}")

if __name__ == "__main__":
    check_excel_structure() 