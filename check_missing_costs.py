#!/usr/bin/env python3
"""
Script to identify items with missing or zero purchase costs
"""

import pandas as pd
import os
from datetime import datetime
from data_manager import DataManager

def check_missing_costs():
    """Check for items with missing or zero purchase costs"""
    
    data_manager = DataManager()
    test_file = "Gridv95.xlsm"
    
    print("=== MISSING COSTS ANALYSIS ===")
    print(f"Analyzing file: {test_file}")
    print(f"File exists: {os.path.exists(test_file)}")
    
    try:
        # Load inventory data
        inventory_dict = data_manager.load_inventory_data_efficient(test_file)
        print(f"Loaded {len(inventory_dict)} inventory items")
        
        # Convert to DataFrame for easier analysis
        inventory_df = pd.DataFrame.from_dict(inventory_dict, orient='index')
        inventory_df.reset_index(inplace=True)
        inventory_df.rename(columns={'index': 'sku'}, inplace=True)
        
        print(f"\nDataFrame shape: {inventory_df.shape}")
        print(f"Columns: {list(inventory_df.columns)}")
        
        # Check for missing purchase_cost column
        if 'purchase_cost' not in inventory_df.columns:
            print("\nERROR: 'purchase_cost' column not found in inventory data!")
            print(f"Available columns: {list(inventory_df.columns)}")
            return
        
        # Analyze purchase costs
        total_items = len(inventory_df)
        zero_cost_items = inventory_df[inventory_df['purchase_cost'] == 0]
        missing_cost_items = inventory_df[inventory_df['purchase_cost'].isna()]
        valid_cost_items = inventory_df[(inventory_df['purchase_cost'] > 0) & (inventory_df['purchase_cost'].notna())]
        
        print(f"\n=== COST ANALYSIS ===")
        print(f"Total items: {total_items}")
        print(f"Items with zero cost: {len(zero_cost_items)} ({len(zero_cost_items)/total_items*100:.1f}%)")
        print(f"Items with missing cost: {len(missing_cost_items)} ({len(missing_cost_items)/total_items*100:.1f}%)")
        print(f"Items with valid cost: {len(valid_cost_items)} ({len(valid_cost_items)/total_items*100:.1f}%)")
        
        # Create detailed report
        report_data = []
        
        # Items with zero cost
        for _, row in zero_cost_items.iterrows():
            report_data.append({
                'SKU': row['sku'],
                'Item Name': row.get('item_name', 'N/A'),
                'Issue': 'Zero Purchase Cost',
                'Purchase Cost': row['purchase_cost'],
                'Average Cost': row.get('average_cost', 'N/A'),
                'Vendor': row.get('vendor', 'N/A'),
                'Qty On Hand': row.get('qty_on_hand', 'N/A'),
                'Is Active': row.get('is_active', 'N/A')
            })
        
        # Items with missing cost
        for _, row in missing_cost_items.iterrows():
            report_data.append({
                'SKU': row['sku'],
                'Item Name': row.get('item_name', 'N/A'),
                'Issue': 'Missing Purchase Cost',
                'Purchase Cost': 'N/A',
                'Average Cost': row.get('average_cost', 'N/A'),
                'Vendor': row.get('vendor', 'N/A'),
                'Qty On Hand': row.get('qty_on_hand', 'N/A'),
                'Is Active': row.get('is_active', 'N/A')
            })
        
        # Create DataFrame for report
        report_df = pd.DataFrame(report_data)
        
        # Save detailed report
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_filename = f"missing_costs_report_{timestamp}.xlsx"
        
        with pd.ExcelWriter(report_filename, engine='openpyxl') as writer:
            # Main report
            report_df.to_excel(writer, sheet_name='Missing Costs', index=False)
            
            # Summary sheet
            summary_data = {
                'Metric': [
                    'Total Items',
                    'Items with Zero Cost',
                    'Items with Missing Cost',
                    'Items with Valid Cost',
                    'Percentage with Issues'
                ],
                'Count': [
                    total_items,
                    len(zero_cost_items),
                    len(missing_cost_items),
                    len(valid_cost_items),
                    f"{((len(zero_cost_items) + len(missing_cost_items)) / total_items * 100):.1f}%"
                ]
            }
            summary_df = pd.DataFrame(summary_data)
            summary_df.to_excel(writer, sheet_name='Summary', index=False)
            
            # Sample of valid items for comparison
            if len(valid_cost_items) > 0:
                sample_valid = valid_cost_items.head(10)[['sku', 'item_name', 'purchase_cost', 'average_cost', 'vendor']]
                sample_valid.to_excel(writer, sheet_name='Sample Valid Items', index=False)
        
        print(f"\n=== REPORT GENERATED ===")
        print(f"Detailed report saved to: {report_filename}")
        print(f"Items with cost issues: {len(report_df)}")
        
        # Show sample of problematic items
        if len(report_df) > 0:
            print(f"\n=== SAMPLE PROBLEMATIC ITEMS ===")
            print(report_df.head(10).to_string(index=False))
            
            # Group by issue type
            issue_counts = report_df['Issue'].value_counts()
            print(f"\n=== ISSUE BREAKDOWN ===")
            for issue, count in issue_counts.items():
                print(f"{issue}: {count} items")
        
        # Check for patterns
        print(f"\n=== PATTERN ANALYSIS ===")
        
        # Check if zero costs are related to specific vendors
        if len(zero_cost_items) > 0:
            vendor_zero_counts = zero_cost_items['vendor'].value_counts()
            print(f"Vendors with zero cost items:")
            for vendor, count in vendor_zero_counts.head(5).items():
                print(f"  {vendor}: {count} items")
        
        # Check if zero costs are related to active/inactive status
        if len(zero_cost_items) > 0:
            active_zero = zero_cost_items[zero_cost_items['is_active'] == True]
            inactive_zero = zero_cost_items[zero_cost_items['is_active'] == False]
            print(f"Zero cost items - Active: {len(active_zero)}, Inactive: {len(inactive_zero)}")
        
        return report_filename
        
    except Exception as e:
        print(f"Error analyzing costs: {e}")
        import traceback
        traceback.print_exc()
        return None

def generate_cost_fix_suggestions():
    """Generate suggestions for fixing cost issues"""
    
    print(f"\n=== COST FIX SUGGESTIONS ===")
    print("1. For items with zero purchase cost:")
    print("   - Check if these are service items or non-inventory items")
    print("   - Verify if costs should be entered manually")
    print("   - Consider if these items need different pricing logic")
    
    print("\n2. For items with missing purchase cost:")
    print("   - Check if data import is complete")
    print("   - Verify source data has cost information")
    print("   - Consider manual cost entry for critical items")
    
    print("\n3. For pricing analysis:")
    print("   - Items with zero/missing costs will be skipped in pricing analysis")
    print("   - Focus on items with valid cost data first")
    print("   - Consider cost estimation for high-value items")

if __name__ == "__main__":
    report_file = check_missing_costs()
    if report_file:
        generate_cost_fix_suggestions()
        print(f"\nReport saved to: {report_file}")
    else:
        print("Failed to generate cost analysis report") 