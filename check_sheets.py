#!/usr/bin/env python3
"""
Simple script to check for specific sheets in Gridv95.xlsm
"""

import pandas as pd
import openpyxl
from pathlib import Path

def check_sheets():
    """Check for SalesReceiptLine and InvoiceLine sheets"""
    try:
        # Get the full path to Gridv95.xlsm
        gridv95_path = Path("../New folder/Gridv95.xlsm")
        
        if not gridv95_path.exists():
            print(f"File not found: {gridv95_path}")
            return
        
        print(f"Examining: {gridv95_path}")
        
        # Load the workbook
        workbook = openpyxl.load_workbook(gridv95_path, read_only=True)
        
        # Check for specific sheets
        sheets = workbook.sheetnames
        print(f"Total sheets: {len(sheets)}")
        
        # Look for sales-related sheets
        sales_sheets = []
        for sheet in sheets:
            if any(keyword in sheet.lower() for keyword in ['sales', 'receipt', 'invoice']):
                sales_sheets.append(sheet)
        
        print(f"\nSales-related sheets found:")
        for sheet in sales_sheets:
            print(f"  - {sheet}")
        
        # Check specifically for the expected sheets
        if 'SalesReceiptLine' in sheets:
            print("\n✓ SalesReceiptLine sheet found")
        else:
            print("\n✗ SalesReceiptLine sheet not found")
            
        if 'InvoiceLine' in sheets:
            print("✓ InvoiceLine sheet found")
        else:
            print("✗ InvoiceLine sheet not found")
        
        # Show first few sheets for reference
        print(f"\nFirst 20 sheets:")
        for i, sheet in enumerate(sheets[:20], 1):
            print(f"  {i:2d}. {sheet}")
        
        workbook.close()
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_sheets() 