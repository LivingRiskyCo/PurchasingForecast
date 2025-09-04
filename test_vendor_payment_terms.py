#!/usr/bin/env python3
"""
Test script for vendor data loading including payment terms
"""

import pandas as pd
from data_manager import DataManager

def test_vendor_data_loading():
    """Test loading vendor data from Vendor worksheet"""
    print("Testing Vendor Data Loading...")
    
    # Initialize data manager
    dm = DataManager()
    
    # Test with a sample Excel file (you'll need to update this path)
    excel_file = "../New folder/Gridv95.xlsm"
    
    try:
        # Load vendor data
        vendor_data = dm.load_vendor_data(excel_file)
        
        if vendor_data:
            print(f"✅ Successfully loaded {len(vendor_data)} vendors")
            
            # Display sample vendor information
            print("\n📋 Sample Vendor Information:")
            for i, (vendor_name, vendor_info) in enumerate(vendor_data.items()):
                if i < 5:  # Show first 5 vendors
                    print(f"  Vendor: {vendor_name}")
                    print(f"    Company: {vendor_info.get('company_name', 'N/A')}")
                    print(f"    Payment Terms: {vendor_info.get('terms', 'N/A')}")
                    print(f"    Phone: {vendor_info.get('phone', 'N/A')}")
                    print(f"    Email: {vendor_info.get('email', 'N/A')}")
                    print(f"    Active: {vendor_info.get('is_active', 'N/A')}")
                    print()
            
            # Test specific vendor lookup
            if vendor_data:
                first_vendor = list(vendor_data.keys())[0]
                print(f"🔍 Testing lookup for vendor: {first_vendor}")
                vendor_info = vendor_data[first_vendor]
                print(f"  Payment Terms: {vendor_info.get('terms', 'N/A')}")
                
        else:
            print("❌ No vendor data loaded")
            
    except Exception as e:
        print(f"❌ Error loading vendor data: {e}")
        import traceback
        traceback.print_exc()

def test_vendor_worksheet_structure():
    """Test the structure of the Vendor worksheet"""
    print("\nTesting Vendor Worksheet Structure...")
    
    try:
        # Try to read the Vendor worksheet directly
        excel_file = "../New folder/Gridv95.xlsm"
        vendor_df = pd.read_excel(excel_file, sheet_name='Vendor')
        
        print(f"✅ Successfully read Vendor worksheet")
        print(f"  Shape: {vendor_df.shape}")
        print(f"  Columns: {list(vendor_df.columns)}")
        
        # Check for specific columns
        expected_columns = ['Name', 'CompanyName', 'Phone', 'Email', 'TermsRefFullName', 'IsActive']
        for col in expected_columns:
            if col in vendor_df.columns:
                print(f"  ✅ Found column: {col}")
            else:
                print(f"  ❌ Missing column: {col}")
        
        # Show sample data
        if len(vendor_df) > 0:
            print(f"\n📊 Sample Vendor Data:")
            sample = vendor_df.head(3)
            for col in ['Name', 'CompanyName', 'TermsRefFullName']:
                if col in sample.columns:
                    print(f"  {col}: {sample[col].tolist()}")
        
    except Exception as e:
        print(f"❌ Error reading Vendor worksheet: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_vendor_data_loading()
    test_vendor_worksheet_structure()
    print("\n🎯 Vendor data testing complete!")

