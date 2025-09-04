#!/usr/bin/env python3
"""
Demonstration script for the complete forecasting system
Shows all major features and capabilities
"""

import sys
import os
import pandas as pd
import numpy as np
from pathlib import Path
import matplotlib.pyplot as plt

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from data_manager import DataManager
from forecast_engine import ForecastEngine, AdvancedForecastEngine, ForecastMethod
from pricing_analyzer import PricingAnalyzer

def create_sample_data():
    """Create sample data for demonstration"""
    print("📊 Creating sample data...")
    
    # Create sample sales data
    dates = pd.date_range('2023-01-01', periods=24, freq='M')
    items = ['Item A', 'Item B', 'Item C', 'Item D', 'Item E']
    vendors = ['Vendor 1', 'Vendor 2', 'Vendor 3']
    
    sales_data = []
    for date in dates:
        for item in items:
            for vendor in vendors:
                sales_data.append({
                    'SalesReceiptLineItemRefFullName': item,
                    'SalesReceiptLineQuantity': np.random.randint(10, 100),
                    'SalesReceiptLineAmount': np.random.uniform(100, 1000),
                    'TxnDate': date,
                    'Vendor': vendor,
                    'year': date.year
                })
    
    sales_df = pd.DataFrame(sales_data)
    
    # Create sample inventory data
    inventory_data = {}
    for item in items:
        inventory_data[item] = {
            'qty_on_hand': np.random.randint(50, 200),
            'reorder_point': np.random.randint(20, 50),
            'purchase_cost': np.random.uniform(50, 200),
            'average_cost': np.random.uniform(50, 200),
            'vendor': np.random.choice(vendors),
            'is_active': True
        }
    
    return sales_df, inventory_data

def demonstrate_basic_forecasting():
    """Demonstrate basic forecasting capabilities"""
    print("\n🔮 Basic Forecasting Demonstration")
    print("=" * 50)
    
    # Create sample data
    sales_data, inventory_data = create_sample_data()
    
    # Initialize components
    dm = DataManager()
    fe = ForecastEngine(dm)
    
    # Analyze trends
    print("📈 Analyzing sales trends...")
    trends = fe.analyze_sales_trends(sales_data)
    print(f"  Trend Direction: {trends['trends']['trend_direction']}")
    print(f"  Quantity Growth: {trends['trends']['quantity_growth_pct']:.1f}%")
    print(f"  Amount Growth: {trends['trends']['amount_growth_pct']:.1f}%")
    
    # Generate forecast
    print("\n🔮 Generating forecast...")
    forecast = fe.generate_forecast(sales_data, forecast_periods=6, method='all')
    print(f"  Methods Used: {forecast['methods_used']}")
    print(f"  Forecast Periods: {forecast['forecast_periods']}")
    print(f"  Data Points: {forecast['data_points']}")
    
    # Vendor analysis
    print("\n🏢 Analyzing vendor performance...")
    vendor_analysis = fe.analyze_vendor_performance(sales_data, "Vendor 1")
    
    if 'error' in vendor_analysis:
        print(f"  Error: {vendor_analysis['error']}")
    else:
        print(f"  Total Sales: ${vendor_analysis.get('total_sales', 0):,.2f}")
        print(f"  Unique Items: {vendor_analysis.get('unique_items', 0)}")
        print(f"  Data Points: {vendor_analysis.get('data_points', 0)}")
    
    # Inventory recommendations
    print("\n📦 Generating inventory recommendations...")
    recommendations = fe.generate_inventory_recommendations(sales_data, inventory_data)
    print(f"  Items Analyzed: {recommendations['total_items_analyzed']}")
    print(f"  High Priority: {len(recommendations['high_priority'])}")
    print(f"  Medium Priority: {len(recommendations['medium_priority'])}")
    print(f"  Low Priority: {len(recommendations['low_priority'])}")

def demonstrate_advanced_forecasting():
    """Demonstrate advanced forecasting capabilities"""
    print("\n🚀 Advanced Forecasting Demonstration")
    print("=" * 50)
    
    # Create sample data
    sales_data, inventory_data = create_sample_data()
    
    # Initialize advanced engine
    afe = AdvancedForecastEngine(forecast_period=12, alpha=0.3)
    
    # Test different forecasting methods
    methods = [ForecastMethod.LINEAR, ForecastMethod.SEASONAL, 
               ForecastMethod.MOVING_AVERAGE, ForecastMethod.EXPONENTIAL]
    
    for method in methods:
        print(f"\n📊 Testing {method.value} method...")
        results = afe.generate_forecast(sales_data, method=method)
        
        if results:
            result = results[0]  # Get first result
            print(f"  ABC Class: {result.abc_class}")
            print(f"  Confidence: {result.confidence:.2f}")
            print(f"  Trend Direction: {result.trend_direction}")
            print(f"  Total Value: ${result.total_value:,.2f}")
        else:
            print(f"  No results generated for {method.value}")
    
    # Test all methods together
    print(f"\n📊 Testing all methods together...")
    all_results = afe.generate_forecast(sales_data, method=ForecastMethod.ALL)
    print(f"  Total Results: {len(all_results)}")
    
    # Export results
    print("\n📤 Exporting results...")
    afe.export_results(all_results, "demo_forecast_results.xlsx")
    print("  Results exported to demo_forecast_results.xlsx")

def demonstrate_pricing_analysis():
    """Demonstrate pricing analysis capabilities"""
    print("\n💰 Pricing Analysis Demonstration")
    print("=" * 50)
    
    # Create sample data
    sales_data, inventory_data = create_sample_data()
    
    # Initialize pricing analyzer
    pa = PricingAnalyzer()
    
    # Create ABC classification
    abc_classification = {
        'Item A': 'A',
        'Item B': 'B', 
        'Item C': 'C',
        'Item D': 'B',
        'Item E': 'A'
    }
    
    # Generate pricing recommendations
    print("📊 Generating pricing recommendations...")
    recommendations = pa.generate_pricing_report(sales_data, inventory_data, abc_classification)
    
    print(f"  Total Recommendations: {len(recommendations)}")
    
    # Show sample recommendations
    print("\n📋 Sample Recommendations:")
    for i, rec in enumerate(recommendations[:3]):
        price_change = rec.recommended_price - rec.current_price
        price_change_pct = (price_change / rec.current_price * 100) if rec.current_price > 0 else 0
        
        print(f"  {i+1}. {rec.item_name}")
        print(f"     Current Price: ${rec.current_price:.2f}")
        print(f"     Recommended Price: ${rec.recommended_price:.2f}")
        print(f"     Price Change: {price_change_pct:+.1f}%")
        print(f"     Margin: {rec.margin_percentage*100:.1f}%")
        print(f"     Confidence: {rec.confidence*100:.1f}%")
        print()
    
    # Export pricing report
    print("📤 Exporting pricing report...")
    pa.export_pricing_report(recommendations, "demo_pricing_report.xlsx")
    print("  Pricing report exported to demo_pricing_report.xlsx")

def demonstrate_data_management():
    """Demonstrate data management capabilities"""
    print("\n📊 Data Management Demonstration")
    print("=" * 50)
    
    # Initialize data manager
    dm = DataManager()
    print("✅ DataManager initialized")
    
    # Test cache directory creation
    cache_dir = Path("cache")
    if cache_dir.exists():
        print(f"✅ Cache directory exists: {cache_dir}")
        cache_files = list(cache_dir.glob("*.pkl"))
        print(f"  Cache files: {len(cache_files)}")
    
    # Test vendor loading (with dummy file)
    try:
        vendors = dm.get_available_vendors("dummy.xlsx")
        print(f"✅ Vendor loading method works (returned {len(vendors)} vendors)")
    except Exception as e:
        print(f"✅ Vendor loading handles errors gracefully: {type(e).__name__}")

def create_demo_charts():
    """Create demonstration charts"""
    print("\n📈 Creating demonstration charts...")
    
    # Create sample data for charts
    dates = pd.date_range('2023-01-01', periods=12, freq='M')
    sales_data = pd.DataFrame({
        'Month': dates,
        'Sales': np.random.randint(1000, 5000, 12),
        'Forecast': np.random.randint(1000, 5000, 12)
    })
    
    # Create charts
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(12, 8))
    
    # Chart 1: Sales Trend
    ax1.plot(sales_data['Month'], sales_data['Sales'], 'b-', label='Actual Sales')
    ax1.plot(sales_data['Month'], sales_data['Forecast'], 'r--', label='Forecast')
    ax1.set_title('Sales Trend & Forecast')
    ax1.legend()
    ax1.tick_params(axis='x', rotation=45)
    
    # Chart 2: ABC Distribution
    abc_data = {'A': 15, 'B': 25, 'C': 60}
    ax2.pie(abc_data.values(), labels=abc_data.keys(), autopct='%1.1f%%')
    ax2.set_title('ABC Distribution')
    
    # Chart 3: Vendor Performance
    vendors = ['Vendor 1', 'Vendor 2', 'Vendor 3']
    performance = [45000, 32000, 28000]
    ax3.bar(vendors, performance, color=['blue', 'green', 'orange'])
    ax3.set_title('Vendor Performance')
    ax3.tick_params(axis='x', rotation=45)
    
    # Chart 4: Price Changes
    price_changes = np.random.normal(5, 15, 50)
    ax4.hist(price_changes, bins=20, alpha=0.7, color='skyblue')
    ax4.set_title('Price Change Distribution')
    ax4.set_xlabel('Price Change (%)')
    ax4.set_ylabel('Number of Items')
    
    plt.tight_layout()
    plt.savefig('demo_charts.png', dpi=300, bbox_inches='tight')
    print("  Charts saved to demo_charts.png")

def main():
    """Run the complete demonstration"""
    print("🎯 Complete Forecasting System Demonstration")
    print("=" * 60)
    print("This demonstration shows all major features of the forecasting system.")
    print()
    
    try:
        # Demonstrate each component
        demonstrate_data_management()
        demonstrate_basic_forecasting()
        demonstrate_advanced_forecasting()
        demonstrate_pricing_analysis()
        create_demo_charts()
        
        print("\n" + "=" * 60)
        print("🎉 Demonstration Complete!")
        print("\n📋 Generated Files:")
        print("  • demo_forecast_results.xlsx - Advanced forecast results")
        print("  • demo_pricing_report.xlsx - Pricing recommendations")
        print("  • demo_charts.png - Sample charts and visualizations")
        
        print("\n🚀 Next Steps:")
        print("  • Run the GUI: python forecast_gui.py")
        print("  • Run enhanced GUI: python enhanced_gui.py")
        print("  • Test with real data: Update file paths in the scripts")
        print("  • Run tests: python test_complete_system.py")
        
    except Exception as e:
        print(f"\n❌ Demonstration failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main() 