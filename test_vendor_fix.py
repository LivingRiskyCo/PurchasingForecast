#!/usr/bin/env python3
"""
Test script to recreate database with corrected vendor mapping
"""

from data_manager import DataManager
import sqlite3
from pathlib import Path

def main():
    print("=== TESTING VENDOR MAPPING FIX ===")
    
    data_manager = DataManager()
    
    # Find the Excel file
    excel_file = None
    for file in Path(".").glob("*.xls*"):
        if "grid" in file.name.lower():
            excel_file = str(file)
            break
    
    if not excel_file:
        print("No Excel file found")
        return
    
    print(f"Using Excel file: {excel_file}")
    
    try:
        # Create database with corrected vendor mapping
        print("Creating database...")
        data_manager.create_database(excel_file)
        print("Database created successfully")
        
        # Check the results
        conn = sqlite3.connect(data_manager.db_path)
        
        # Check vendors in sales_data
        cursor = conn.execute("SELECT DISTINCT vendor FROM sales_data WHERE vendor != '' LIMIT 10")
        vendors = cursor.fetchall()
        print(f"Vendors in sales_data (non-empty): {[vendor[0] for vendor in vendors]}")
        
        # Check total records with vendor info
        cursor = conn.execute("SELECT COUNT(*) FROM sales_data WHERE vendor != ''")
        vendor_records = cursor.fetchone()[0]
        print(f"Records with vendor info: {vendor_records}")
        
        # Check for 'olfa' specifically
        cursor = conn.execute("SELECT COUNT(*) FROM sales_data WHERE vendor LIKE '%olfa%'")
        olfa_count = cursor.fetchone()[0]
        print(f"Records for vendor containing 'olfa': {olfa_count}")
        
        # Check inventory vendors
        cursor = conn.execute("SELECT DISTINCT vendor FROM inventory_data WHERE vendor LIKE '%olfa%'")
        olfa_inventory = cursor.fetchall()
        print(f"Inventory vendors containing 'olfa': {[v[0] for v in olfa_inventory]}")
        
        conn.close()
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main() 