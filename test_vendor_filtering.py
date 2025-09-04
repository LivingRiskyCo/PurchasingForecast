#!/usr/bin/env python3
"""
Test script for vendor filtering functionality
"""

import logging
import sys
from pathlib import Path

# Add the current directory to the path so we can import our modules
sys.path.append(str(Path(__file__).parent))

from data_manager import DataManager
from forecast_engine import AdvancedForecastEngine

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s:%(name)s:%(message)s')
logger = logging.getLogger(__name__)

def test_vendor_filtering():
    """Test vendor filtering functionality"""
    
    # Path to the Excel file
    excel_file = "../New folder/Gridv95.xlsm"
    
    if not Path(excel_file).exists():
        logger.error(f"Excel file not found: {excel_file}")
        return
    
    logger.info("🧪 Testing vendor filtering functionality...")
    
    # Initialize components
    dm = DataManager()
    forecast_engine = AdvancedForecastEngine()
    
    try:
        # Get available vendors
        logger.info("📋 Getting available vendors...")
        vendors = dm.get_available_vendors(excel_file)
        logger.info(f"Found {len(vendors)} vendors")
        
        if len(vendors) == 0:
            logger.error("No vendors found!")
            return
        
        # Test with first few vendors
        test_vendors = vendors[:3]
        
        for vendor in test_vendors:
            logger.info(f"🔍 Testing vendor: {vendor}")
            
            try:
                # Load vendor-specific sales data
                sales_data = dm.load_sales_data_by_vendor(excel_file, vendor, max_rows=5000)
                logger.info(f"   📊 Sales records: {len(sales_data)}")
                
                # Load vendor-specific inventory data
                inventory_data = dm.load_inventory_data_by_vendor(excel_file, vendor)
                logger.info(f"   📦 Inventory items: {len(inventory_data)}")
                
                if len(sales_data) > 0 and len(inventory_data) > 0:
                    # Clean the sales data
                    cleaned_sales = forecast_engine._clean_sales_data(sales_data)
                    logger.info(f"   ✅ Cleaned sales data: {len(cleaned_sales)} records")
                    
                    # Test ABC classification
                    abc_classification = forecast_engine.calculate_abc_classification(cleaned_sales, inventory_data)
                    logger.info(f"   📈 ABC classification: {len(abc_classification)} items classified")
                    
                    # Test forecasting
                    forecast_results = forecast_engine.generate_forecast(
                        cleaned_sales, 
                        inventory_data,
                        selected_items=list(inventory_data.keys())[:5]  # Test with first 5 items
                    )
                    logger.info(f"   🎯 Forecast results: {len(forecast_results)} items")
                    
                else:
                    logger.warning(f"   ⚠️ No data available for vendor: {vendor}")
                    
            except Exception as e:
                logger.error(f"   ❌ Error processing vendor {vendor}: {e}")
                continue
        
        logger.info("✅ Vendor filtering test completed!")
        
    except Exception as e:
        logger.error(f"❌ Error in vendor filtering test: {e}")

if __name__ == "__main__":
    test_vendor_filtering() 