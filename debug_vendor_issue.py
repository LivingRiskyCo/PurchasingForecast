#!/usr/bin/env python3
"""
Debug script to investigate vendor data issue
"""

import pandas as pd
import sqlite3
from pathlib import Path
from data_manager import DataManager

def main():
    print("=== VENDOR DATA DEBUG ===")
    
    # Check if database exists
    db_path = Path("cache/forecast_data.db")
    print(f"Database path: {db_path}")
    print(f"Database exists: {db_path.exists()}")
    print(f"Database size: {db_path.stat().st_size if db_path.exists() else 0} bytes")
    
    if db_path.exists():
        # Check database structure
        conn = sqlite3.connect(db_path)
        cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        print(f"Tables in database: {[table[0] for table in tables]}")
        
        # Check sales_data table
        if ('sales_data',) in tables:
            cursor = conn.execute("PRAGMA table_info(sales_data)")
            columns = cursor.fetchall()
            print(f"Sales_data columns: {[col[1] for col in columns]}")
            
            # Check vendor data
            cursor = conn.execute("SELECT DISTINCT vendor FROM sales_data LIMIT 10")
            vendors = cursor.fetchall()
            print(f"Vendors in sales_data: {[vendor[0] for vendor in vendors]}")
            
            # Check total records
            cursor = conn.execute("SELECT COUNT(*) FROM sales_data")
            count = cursor.fetchone()[0]
            print(f"Total sales records: {count}")
            
            # Check for 'olfa' specifically
            cursor = conn.execute("SELECT COUNT(*) FROM sales_data WHERE vendor = 'olfa'")
            olfa_count = cursor.fetchone()[0]
            print(f"Records for vendor 'olfa': {olfa_count}")
            
            # Check for case variations
            cursor = conn.execute("SELECT DISTINCT vendor FROM sales_data WHERE LOWER(vendor) LIKE '%olfa%'")
            olfa_variations = cursor.fetchall()
            print(f"Vendor variations containing 'olfa': {[v[0] for v in olfa_variations]}")
        
        # Check inventory_data table
        if ('inventory_data',) in tables:
            cursor = conn.execute("PRAGMA table_info(inventory_data)")
            columns = cursor.fetchall()
            print(f"Inventory_data columns: {[col[1] for col in columns]}")
            
            # Check vendor data
            cursor = conn.execute("SELECT DISTINCT vendor FROM inventory_data LIMIT 10")
            vendors = cursor.fetchall()
            print(f"Vendors in inventory_data: {[vendor[0] for vendor in vendors]}")
            
            # Check total records
            cursor = conn.execute("SELECT COUNT(*) FROM inventory_data")
            count = cursor.fetchone()[0]
            print(f"Total inventory records: {count}")
        
        conn.close()
    else:
        print("Database does not exist!")
    
    # Test data manager
    print("\n=== TESTING DATA MANAGER ===")
    data_manager = DataManager()
    
    # Check available vendors from Excel
    excel_file = "Gridv95.xlsm"  # Adjust path as needed
    if Path(excel_file).exists():
        vendors = data_manager.get_available_vendors(excel_file)
        print(f"Available vendors from Excel: {vendors}")
        
        # Check if 'olfa' is in the list
        olfa_vendors = [v for v in vendors if 'olfa' in v.lower()]
        print(f"Vendors containing 'olfa': {olfa_vendors}")
    else:
        print(f"Excel file {excel_file} not found")
    
    # Test database creation
    print("\n=== TESTING DATABASE CREATION ===")
    if Path(excel_file).exists():
        try:
            data_manager.create_database(excel_file)
            print("Database created successfully")
            
            # Check the database again
            conn = sqlite3.connect(data_manager.db_path)
            cursor = conn.execute("SELECT DISTINCT vendor FROM sales_data LIMIT 10")
            vendors = cursor.fetchall()
            print(f"Vendors after database creation: {[vendor[0] for vendor in vendors]}")
            
            # Check for 'olfa' specifically
            cursor = conn.execute("SELECT COUNT(*) FROM sales_data WHERE vendor = 'olfa'")
            olfa_count = cursor.fetchone()[0]
            print(f"Records for vendor 'olfa' after creation: {olfa_count}")
            
            conn.close()
        except Exception as e:
            print(f"Error creating database: {e}")

if __name__ == "__main__":
    main() 