#!/usr/bin/env python3
"""
Test script for vendor-specific data loading
"""

import pandas as pd
from pathlib import Path
from data_manager import DataManager
from forecast_engine import AdvancedForecastEngine

def test_vendor_loading():
    """Test vendor-specific data loading and forecasting"""
    
    print("🧪 Testing vendor-specific data loading...")
    
    # Initialize components
    dm = DataManager()
    engine = AdvancedForecastEngine(forecast_period=60)  # 60-day default
    
    excel_file = "../New folder/Gridv95.xlsm"
    
    # Get available vendors
    vendors = dm.get_available_vendors(excel_file)
    print(f"📋 Found {len(vendors)} vendors")
    
    # Test with first few vendors
    test_vendors = vendors[:3]
    
    for vendor in test_vendors:
        print(f"\n🔍 Testing vendor: {vendor}")
        
        try:
            # Load vendor-specific data
            sales_data = dm.load_sales_data_by_vendor(excel_file, vendor, max_rows=5000)
            inventory_data = dm.load_inventory_data_by_vendor(excel_file, vendor)
            
            print(f"   📊 Sales records: {len(sales_data)}")
            print(f"   📦 Inventory items: {len(inventory_data)}")
            
            if len(sales_data) > 0 and len(inventory_data) > 0:
                # Test forecasting
                results = engine.generate_forecast(sales_data, inventory_data)
                print(f"   📈 Forecast results: {len(results)} items")
                
                # Show sample results
                if results:
                    print("   📋 Sample forecast results:")
                    for i, result in enumerate(results[:3]):
                        print(f"      {i+1}. {result.item_name} (ABC: {result.abc_class}, Forecast: {result.forecast_qty:.2f})")
            else:
                print("   ⚠️  No data available for forecasting")
                
        except Exception as e:
            print(f"   ❌ Error processing vendor {vendor}: {e}")
    
    print(f"\n✅ Vendor-specific loading test completed!")

if __name__ == "__main__":
    test_vendor_loading() 