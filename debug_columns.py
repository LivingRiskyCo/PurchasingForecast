#!/usr/bin/env python3
"""
Debug script to identify column name conflicts
"""

import pandas as pd
from pathlib import Path

def debug_columns():
    """Debug column name conflicts"""
    try:
        gridv95_path = Path("../New folder/Gridv95.xlsm")
        
        print("Loading SalesReceiptLine data...")
        sr_data = pd.read_excel(gridv95_path, sheet_name='SalesReceiptLine', nrows=5)
        print(f"SalesReceiptLine columns ({len(sr_data.columns)}):")
        for i, col in enumerate(sr_data.columns, 1):
            print(f"  {i:2d}. {col}")
        
        print("\nLoading InvoiceLine data...")
        inv_data = pd.read_excel(gridv95_path, sheet_name='InvoiceLine', nrows=5)
        print(f"InvoiceLine columns ({len(inv_data.columns)}):")
        for i, col in enumerate(inv_data.columns, 1):
            print(f"  {i:2d}. {col}")
        
        # Check for common columns
        sr_cols = set(sr_data.columns)
        inv_cols = set(inv_data.columns)
        common_cols = sr_cols.intersection(inv_cols)
        
        print(f"\nCommon columns ({len(common_cols)}):")
        for col in sorted(common_cols):
            print(f"  - {col}")
        
        # Test concatenation with suffixes
        print(f"\nTesting concatenation with suffixes...")
        sr_data['source'] = 'SalesReceipt'
        inv_data['source'] = 'Invoice'
        
        # Add suffixes to avoid conflicts
        sr_data_suffix = sr_data.add_suffix('_sr')
        inv_data_suffix = inv_data.add_suffix('_inv')
        
        # Rename source column back
        sr_data_suffix = sr_data_suffix.rename(columns={'source_sr': 'source'})
        inv_data_suffix = inv_data_suffix.rename(columns={'source_inv': 'source'})
        
        print(f"SalesReceiptLine with suffix: {len(sr_data_suffix.columns)} columns")
        print(f"InvoiceLine with suffix: {len(inv_data_suffix.columns)} columns")
        
        # Test concatenation
        combined = pd.concat([sr_data_suffix, inv_data_suffix], ignore_index=True)
        print(f"Combined data: {len(combined)} rows, {len(combined.columns)} columns")
        print("✅ Concatenation successful!")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    debug_columns() 