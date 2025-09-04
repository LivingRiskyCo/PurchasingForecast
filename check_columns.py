#!/usr/bin/env python3
"""
Script to check column names in SalesReceiptLine and InvoiceLine sheets
"""

import pandas as pd
from pathlib import Path

def check_columns():
    """Check column names in sales sheets"""
    try:
        gridv95_path = Path("../New folder/Gridv95.xlsm")
        
        if not gridv95_path.exists():
            print(f"File not found: {gridv95_path}")
            return
        
        print(f"Checking columns in: {gridv95_path}")
        
        # Check SalesReceiptLine sheet
        print("\n=== SalesReceiptLine Sheet ===")
        try:
            sr_data = pd.read_excel(gridv95_path, sheet_name='SalesReceiptLine', nrows=5)
            print(f"Columns ({len(sr_data.columns)}):")
            for i, col in enumerate(sr_data.columns, 1):
                print(f"  {i:2d}. {col}")
            print(f"\nShape: {sr_data.shape}")
            print("\nSample data:")
            print(sr_data.head(2).to_string())
        except Exception as e:
            print(f"Error reading SalesReceiptLine: {e}")
        
        # Check InvoiceLine sheet
        print("\n=== InvoiceLine Sheet ===")
        try:
            inv_data = pd.read_excel(gridv95_path, sheet_name='InvoiceLine', nrows=5)
            print(f"Columns ({len(inv_data.columns)}):")
            for i, col in enumerate(inv_data.columns, 1):
                print(f"  {i:2d}. {col}")
            print(f"\nShape: {inv_data.shape}")
            print("\nSample data:")
            print(inv_data.head(2).to_string())
        except Exception as e:
            print(f"Error reading InvoiceLine: {e}")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_columns() 