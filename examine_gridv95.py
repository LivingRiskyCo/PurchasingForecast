#!/usr/bin/env python3
"""
Script to examine Gridv95.xlsm and identify pricing worksheets
"""

import pandas as pd
import openpyxl
from pathlib import Path

def examine_excel_file(file_path):
    """Examine the Excel file and list all worksheets"""
    try:
        # Get the full path to Gridv95.xlsm
        gridv95_path = Path(file_path)
        
        if not gridv95_path.exists():
            print(f"❌ File not found: {gridv95_path}")
            return
        
        print(f"📊 Examining: {gridv95_path}")
        print(f"📏 File size: {gridv95_path.stat().st_size / (1024*1024):.1f} MB")
        
        # Load the workbook
        workbook = openpyxl.load_workbook(gridv95_path, read_only=True)
        
        print(f"\n📋 Worksheets found ({len(workbook.sheetnames)} total):")
        print("=" * 50)
        
        # Categorize worksheets
        pricing_sheets = []
        cost_sheets = []
        import_sheets = []
        other_sheets = []
        
        for i, sheet_name in enumerate(workbook.sheetnames, 1):
            print(f"{i:2d}. {sheet_name}")
            
            # Categorize based on name patterns
            sheet_lower = sheet_name.lower()
            if any(keyword in sheet_lower for keyword in ['cost', 'pricing', 'price']):
                cost_sheets.append(sheet_name)
            elif any(keyword in sheet_lower for keyword in ['import', '-import']):
                import_sheets.append(sheet_name)
            elif any(keyword in sheet_lower for keyword in ['distributor', 'wholesale', 'strategic', 'partner']):
                pricing_sheets.append(sheet_name)
            else:
                other_sheets.append(sheet_name)
        
        print(f"\n🎯 Pricing Tier Worksheets:")
        print("-" * 30)
        for sheet in pricing_sheets:
            print(f"  • {sheet}")
        
        print(f"\n💰 Cost Worksheets:")
        print("-" * 20)
        for sheet in cost_sheets:
            print(f"  • {sheet}")
        
        print(f"\n📦 Import Worksheets:")
        print("-" * 20)
        for sheet in import_sheets:
            print(f"  • {sheet}")
        
        print(f"\n📊 Other Worksheets:")
        print("-" * 20)
        for sheet in other_sheets[:10]:  # Show first 10
            print(f"  • {sheet}")
        if len(other_sheets) > 10:
            print(f"  ... and {len(other_sheets) - 10} more")
        
        # Try to examine a few key pricing sheets
        print(f"\n🔍 Examining key pricing sheets:")
        print("=" * 50)
        
        key_sheets = ['distributor', 'wholesale', 'strategic', 'partner', 'cost']
        for sheet_name in workbook.sheetnames:
            if any(keyword in sheet_name.lower() for keyword in key_sheets):
                try:
                    # Read first few rows to understand structure
                    df = pd.read_excel(gridv95_path, sheet_name=sheet_name, nrows=5)
                    print(f"\n📋 {sheet_name}:")
                    print(f"   Columns: {list(df.columns)}")
                    print(f"   Shape: {df.shape}")
                    print(f"   Sample data:")
                    print(df.head(2).to_string())
                    print("-" * 40)
                except Exception as e:
                    print(f"❌ Error reading {sheet_name}: {e}")
        
        workbook.close()
        
    except Exception as e:
        print(f"❌ Error examining file: {e}")

if __name__ == "__main__":
    # Try to find Gridv95.xlsm in different locations
    possible_paths = [
        "../New folder/Gridv95.xlsm",
        "../../New folder/Gridv95.xlsm",
        "Gridv95.xlsm"
    ]
    
    for path in possible_paths:
        if Path(path).exists():
            examine_excel_file(path)
            break
    else:
        print("❌ Gridv95.xlsm not found in expected locations")
        print("Please ensure the file is accessible from the python_forecasting_system directory") 