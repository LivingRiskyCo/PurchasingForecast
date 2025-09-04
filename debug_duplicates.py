#!/usr/bin/env python3
"""
Debug script to check for duplicate columns
"""

import pandas as pd
from pathlib import Path

def debug_duplicates():
    """Debug duplicate columns"""
    try:
        gridv95_path = Path("../New folder/Gridv95.xlsm")
        
        print("Loading SalesReceiptLine data...")
        sr_data = pd.read_excel(gridv95_path, sheet_name='SalesReceiptLine', nrows=5)
        print(f"SalesReceiptLine shape: {sr_data.shape}")
        
        # Check for duplicate columns
        sr_duplicates = sr_data.columns[sr_data.columns.duplicated()].tolist()
        print(f"SalesReceiptLine duplicate columns: {len(sr_duplicates)}")
        for col in sr_duplicates:
            print(f"  - {col}")
        
        print("\nLoading InvoiceLine data...")
        inv_data = pd.read_excel(gridv95_path, sheet_name='InvoiceLine', nrows=5)
        print(f"InvoiceLine shape: {inv_data.shape}")
        
        # Check for duplicate columns
        inv_duplicates = inv_data.columns[inv_data.columns.duplicated()].tolist()
        print(f"InvoiceLine duplicate columns: {len(inv_duplicates)}")
        for col in inv_duplicates:
            print(f"  - {col}")
        
        # Test with suffixes
        print(f"\nTesting with suffixes...")
        sr_data['source'] = 'SalesReceipt'
        inv_data['source'] = 'Invoice'
        
        sr_suffix = sr_data.add_suffix('_sr')
        inv_suffix = inv_data.add_suffix('_inv')
        
        # Check for duplicates after adding suffixes
        sr_suffix_duplicates = sr_suffix.columns[sr_suffix.columns.duplicated()].tolist()
        inv_suffix_duplicates = inv_suffix.columns[inv_suffix.columns.duplicated()].tolist()
        
        print(f"SalesReceiptLine with suffix - duplicate columns: {len(sr_suffix_duplicates)}")
        for col in sr_suffix_duplicates:
            print(f"  - {col}")
        
        print(f"InvoiceLine with suffix - duplicate columns: {len(inv_suffix_duplicates)}")
        for col in inv_suffix_duplicates:
            print(f"  - {col}")
        
        # Try concatenation
        print(f"\nTesting concatenation...")
        try:
            combined = pd.concat([sr_suffix, inv_suffix], ignore_index=True)
            print(f"✅ Concatenation successful: {combined.shape}")
        except Exception as e:
            print(f"❌ Concatenation failed: {e}")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    debug_duplicates() 