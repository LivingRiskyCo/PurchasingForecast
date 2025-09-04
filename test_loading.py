#!/usr/bin/env python3
"""
Test script to verify data loading works
"""

import os
from pathlib import Path
from forecast_engine import AdvancedForecastEngine

def test_data_loading():
    """Test loading data from Gridv95.xlsm"""
    try:
        # Get the file path
        gridv95_path = Path("../New folder/Gridv95.xlsm")
        
        if not gridv95_path.exists():
            print(f"❌ File not found: {gridv95_path}")
            return
        
        print(f"✅ File found: {gridv95_path}")
        print(f"📏 File size: {gridv95_path.stat().st_size / (1024*1024):.1f} MB")
        
        # Initialize engine
        engine = AdvancedForecastEngine()
        
        print("\n🔄 Loading sales data...")
        try:
            sales_data = engine.load_sales_data(str(gridv95_path), str(gridv95_path))
            print(f"✅ Sales data loaded: {len(sales_data)} records")
            print(f"   Columns: {list(sales_data.columns)}")
            print(f"   Date range: {sales_data['TxnDate'].min()} to {sales_data['TxnDate'].max()}")
            print(f"   Unique items: {sales_data['ItemRefFullName'].nunique()}")
        except Exception as e:
            print(f"❌ Error loading sales data: {e}")
            return
        
        print("\n🔄 Loading inventory data...")
        try:
            items = engine.load_inventory_data(str(gridv95_path))
            print(f"✅ Inventory data loaded: {len(items)} items")
            
            # Show some sample items
            print("   Sample items:")
            for i, (full_name, item) in enumerate(list(items.items())[:5]):
                print(f"     {i+1}. {item.item_name} (Qty: {item.qty_on_hand}, Vendor: {item.vendor})")
        except Exception as e:
            print(f"❌ Error loading inventory data: {e}")
            return
        
        print("\n🔄 Testing forecast generation...")
        try:
            results = engine.generate_forecast(sales_data, items)
            print(f"✅ Forecast generated: {len(results)} items")
            
            # Show some sample results
            print("   Sample results:")
            for i, result in enumerate(results[:5]):
                print(f"     {i+1}. {result.item_name} (ABC: {result.abc_class}, Forecast: {result.forecast_qty:.2f})")
        except Exception as e:
            print(f"❌ Error generating forecast: {e}")
            return
        
        print("\n✅ All tests passed! The forecasting system is working correctly.")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")

if __name__ == "__main__":
    test_data_loading() 