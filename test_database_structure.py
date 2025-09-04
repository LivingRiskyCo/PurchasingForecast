#!/usr/bin/env python3
"""
Test script to check database structure and data quality
"""

import sqlite3
import pandas as pd
from pathlib import Path

def check_database_structure():
    """Check the database structure and data quality"""
    
    db_path = Path("forecast_data.db")
    
    if not db_path.exists():
        print("Database doesn't exist")
        return
    
    conn = sqlite3.connect(db_path)
    
    try:
        # Check tables
        cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        print(f"Tables in database: {[table[0] for table in tables]}")
        
        # Check sales_data structure
        if ('sales_data',) in tables:
            print("\n=== SALES_DATA TABLE ===")
            cursor = conn.execute("PRAGMA table_info(sales_data)")
            columns = cursor.fetchall()
            print("Columns:")
            for col in columns:
                print(f"  {col[1]} ({col[2]})")
            
            # Check data
            sales_count = conn.execute("SELECT COUNT(*) FROM sales_data").fetchone()[0]
            print(f"Sales records: {sales_count}")
            
            if sales_count > 0:
                sales_sample = pd.read_sql_query("SELECT * FROM sales_data LIMIT 5", conn)
                print("Sample sales data:")
                print(sales_sample)
        
        # Check inventory_data structure
        if ('inventory_data',) in tables:
            print("\n=== INVENTORY_DATA TABLE ===")
            cursor = conn.execute("PRAGMA table_info(inventory_data)")
            columns = cursor.fetchall()
            print("Columns:")
            for col in columns:
                print(f"  {col[1]} ({col[2]})")
            
            # Check data
            inventory_count = conn.execute("SELECT COUNT(*) FROM inventory_data").fetchone()[0]
            print(f"Inventory records: {inventory_count}")
            
            if inventory_count > 0:
                inventory_sample = pd.read_sql_query("SELECT * FROM inventory_data LIMIT 5", conn)
                print("Sample inventory data:")
                print(inventory_sample)
                
                # Check for duplicate columns in the DataFrame
                print(f"Inventory DataFrame columns: {list(inventory_sample.columns)}")
                print(f"Duplicate columns: {inventory_sample.columns[inventory_sample.columns.duplicated()].tolist()}")
        
    except Exception as e:
        print(f"Error checking database: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    check_database_structure() 