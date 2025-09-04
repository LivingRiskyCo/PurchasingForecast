#!/usr/bin/env python3
"""
Debug script to test item matching and fixed weighted average forecast
"""

import pandas as pd
import numpy as np
from data_manager import DataManager
from forecast_engine import AdvancedForecastEngine, ForecastMethod
import os

def debug_item_matching_and_forecast():
    print("=== DEBUGGING ITEM MATCHING AND FORECAST ===")
    
    test_file = "../New folder/Gridv95.xlsm"
    if not os.path.exists(test_file):
        print(f"❌ Test file not found: {test_file}")
        return
    
    print(f"✓ Test file found: {test_file}")
    
    # Load data
    data_manager = DataManager()
    
    # Load inventory data
    print("\n--- Loading Inventory Data ---")
    inventory_dict = data_manager.load_inventory_data_efficient(test_file)
    inventory_df = pd.DataFrame.from_dict(inventory_dict, orient='index')
    inventory_df.reset_index(inplace=True)
    inventory_df.rename(columns={'index': 'sku'}, inplace=True)
    if 'full_name' not in inventory_df.columns:
        inventory_df['full_name'] = inventory_df['sku']
    else:
        inventory_df['full_name'] = inventory_df['sku']
    
    print(f"✓ Inventory data loaded: {len(inventory_df)} items")
    print(f"✓ Inventory columns: {list(inventory_df.columns)}")
    print(f"✓ Sample inventory items:")
    for i, item in enumerate(inventory_df['full_name'].head(5)):
        print(f"  {i+1}. {item}")
    
    # Load sales data
    print("\n--- Loading Sales Data ---")
    sales_data = data_manager.load_sales_data_efficient(test_file, max_rows=500000)
    print(f"✓ Sales data loaded: {len(sales_data)} records")
    print(f"✓ Sales columns: {list(sales_data.columns)}")
    
    # Find item columns in sales data
    item_columns = [col for col in sales_data.columns if 'item' in col.lower() or 'name' in col.lower()]
    print(f"✓ Item columns in sales data: {item_columns}")
    
    # Check for unique items in sales data
    sales_items = set()
    for col in item_columns:
        if col in sales_data.columns:
            items = sales_data[col].dropna().unique()
            sales_items.update(items)
            print(f"✓ {col}: {len(items)} unique items")
    
    print(f"✓ Total unique items in sales data: {len(sales_items)}")
    print(f"✓ Sample sales items:")
    for i, item in enumerate(list(sales_items)[:5]):
        print(f"  {i+1}. {item}")
    
    # Check for matches between inventory and sales
    inventory_items = set(inventory_df['full_name'].unique())
    matches = inventory_items.intersection(sales_items)
    
    print(f"\n--- Item Matching Analysis ---")
    print(f"✓ Inventory items: {len(inventory_items)}")
    print(f"✓ Sales items: {len(sales_items)}")
    print(f"✓ Matches: {len(matches)}")
    print(f"✓ Match percentage: {len(matches)/len(inventory_items)*100:.1f}%")
    
    if matches:
        print(f"✓ Sample matches:")
        for i, item in enumerate(list(matches)[:5]):
            print(f"  {i+1}. {item}")
    else:
        print("❌ No matches found!")
        print("This explains why forecasts return 0 items.")
        return
    
    # Test forecast with matching items only
    print(f"\n--- Testing Forecast with Matching Items ---")
    filtered_inventory_df = inventory_df[inventory_df['full_name'].isin(matches)].copy()
    print(f"✓ Filtered inventory: {len(filtered_inventory_df)} items")
    
    # Test the forecast engine
    forecast_engine = AdvancedForecastEngine()
    forecast_engine.forecast_period = 30
    
    try:
        results = forecast_engine.generate_forecast(
            sales_data=sales_data,
            items=filtered_inventory_df,
            method=ForecastMethod.WEIGHTED_AVERAGE
        )
        
        print(f"✓ Forecast results: {len(results)} items")
        
        if results:
            print(f"✓ Sample forecast results:")
            for i, result in enumerate(results[:3]):
                print(f"  {i+1}. {result.item_name}: {result.quantities[:3]} (confidence: {result.confidence:.2f})")
            
            # Test ABC classification
            abc_classification = forecast_engine.calculate_abc_classification(sales_data, filtered_inventory_df)
            print(f"✓ ABC classification: {len(abc_classification)} items classified")
            
            # Show ABC distribution
            abc_counts = {}
            for item, abc_class in abc_classification.items():
                abc_counts[abc_class] = abc_counts.get(abc_class, 0) + 1
            
            print(f"✓ ABC distribution:")
            for abc_class, count in abc_counts.items():
                print(f"  {abc_class}: {count} items")
        else:
            print("❌ No forecast results generated")
            
    except Exception as e:
        print(f"❌ Error in forecast: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_item_matching_and_forecast() 