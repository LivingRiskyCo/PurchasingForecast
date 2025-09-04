#!/usr/bin/env python3
"""
Test script to load data and check for issues
"""

import pandas as pd
from pathlib import Path
from data_manager import DataManager

def test_data_loading():
    """Test data loading and check for issues"""
    
    # Find Excel file
    excel_files = list(Path(".").glob("*.xls*"))
    if not excel_files:
        print("No Excel files found in current directory")
        return
    
    excel_file = str(excel_files[0])
    print(f"Using Excel file: {excel_file}")
    
    # Initialize data manager
    dm = DataManager()
    
    # Test inventory data loading
    print("\n=== TESTING INVENTORY DATA LOADING ===")
    try:
        inventory_dict = dm.load_inventory_data_efficient(excel_file)
        print(f"Inventory items loaded: {len(inventory_dict)}")
        
        if inventory_dict:
            # Convert to DataFrame to check structure
            inventory_df = pd.DataFrame.from_dict(inventory_dict, orient='index')
            print(f"Inventory DataFrame shape: {inventory_df.shape}")
            print(f"Inventory DataFrame columns: {list(inventory_df.columns)}")
            
            # Check for duplicate columns
            duplicate_cols = inventory_df.columns[inventory_df.columns.duplicated()].tolist()
            if duplicate_cols:
                print(f"WARNING: Duplicate columns found: {duplicate_cols}")
            else:
                print("No duplicate columns found")
            
            # Show sample data
            print("\nSample inventory data:")
            print(inventory_df.head())
            
            # Check data types
            print("\nData types:")
            print(inventory_df.dtypes)
            
    except Exception as e:
        print(f"Error loading inventory data: {e}")
    
    # Test sales data loading
    print("\n=== TESTING SALES DATA LOADING ===")
    try:
        sales_data = dm.load_sales_data_efficient(excel_file, max_rows=1000)
        print(f"Sales records loaded: {len(sales_data)}")
        print(f"Sales data columns: {list(sales_data.columns)}")
        
        if len(sales_data) > 0:
            print("\nSample sales data:")
            print(sales_data.head())
            
    except Exception as e:
        print(f"Error loading sales data: {e}")
    
    # Test database creation
    print("\n=== TESTING DATABASE CREATION ===")
    try:
        dm.create_database(excel_file)
        print("Database created successfully")
        
        # Check database structure
        from test_database_structure import check_database_structure
        check_database_structure()
        
    except Exception as e:
        print(f"Error creating database: {e}")

if __name__ == "__main__":
    test_data_loading() 