#!/usr/bin/env python3
"""
Comprehensive test script for the complete forecasting system
"""

import sys
import os
import pandas as pd
import numpy as np
from pathlib import Path

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Global imports
from data_manager import DataManager
from forecast_engine import ForecastEngine, AdvancedForecastEngine, ForecastMethod, ForecastResult
from pricing_analyzer import PricingAnalyzer
from forecast_gui import ForecastingGUI
from enhanced_gui import EnhancedForecastGUI

def test_imports():
    """Test all imports"""
    print("🔍 Testing imports...")
    
    try:
        # Test DataManager
        dm = DataManager()
        print("✅ DataManager imported and instantiated successfully")
    except Exception as e:
        print(f"❌ DataManager import failed: {e}")
        return False
    
    try:
        # Test ForecastEngine classes
        fe = ForecastEngine(None)
        afe = AdvancedForecastEngine()
        print("✅ ForecastEngine classes imported and instantiated successfully")
    except Exception as e:
        print(f"❌ ForecastEngine import failed: {e}")
        return False
    
    try:
        # Test PricingAnalyzer
        pa = PricingAnalyzer()
        print("✅ PricingAnalyzer imported and instantiated successfully")
    except Exception as e:
        print(f"❌ PricingAnalyzer import failed: {e}")
        return False
    
    try:
        # Test GUI classes (without showing windows)
        import tkinter as tk
        root1 = tk.Tk()
        root1.withdraw()
        fg = ForecastingGUI(root1)
        root1.destroy()
        
        root2 = tk.Tk()
        root2.withdraw()
        efg = EnhancedForecastGUI(root2)
        root2.destroy()
        print("✅ GUI classes imported and instantiated successfully")
    except Exception as e:
        print(f"❌ GUI import failed: {e}")
        return False
    
    return True

def test_data_manager():
    """Test data manager functionality"""
    print("\n📊 Testing DataManager...")
    
    try:
        dm = DataManager()
        print("✅ DataManager initialized successfully")
        
        # Test vendor loading (without actual file)
        vendors = dm.get_available_vendors("test.xlsx")
        print(f"✅ get_available_vendors method works (returned {len(vendors)} vendors)")
        
        return True
    except Exception as e:
        print(f"❌ DataManager test failed: {e}")
        return False

def test_forecast_engine():
    """Test forecast engine functionality"""
    print("\n🔮 Testing ForecastEngine...")
    
    try:
        # Test basic ForecastEngine
        fe = ForecastEngine(None)  # No data manager needed for basic tests
        print("✅ ForecastEngine initialized successfully")
        
        # Test AdvancedForecastEngine
        afe = AdvancedForecastEngine(forecast_period=12, alpha=0.3)
        print("✅ AdvancedForecastEngine initialized successfully")
        
        # Test ForecastMethod enum
        methods = list(ForecastMethod)
        print(f"✅ ForecastMethod enum has {len(methods)} methods: {[m.value for m in methods]}")
        
        return True
    except Exception as e:
        print(f"❌ ForecastEngine test failed: {e}")
        return False

def test_pricing_analyzer():
    """Test pricing analyzer functionality"""
    print("\n💰 Testing PricingAnalyzer...")
    
    try:
        pa = PricingAnalyzer()
        print("✅ PricingAnalyzer initialized successfully")
        
        # Test pricing tiers
        tiers = pa.pricing_tiers
        print(f"✅ Pricing tiers configured: {list(tiers.keys())}")
        
        return True
    except Exception as e:
        print(f"❌ PricingAnalyzer test failed: {e}")
        return False

def test_forecast_methods():
    """Test different forecasting methods"""
    print("\n📈 Testing forecasting methods...")
    
    try:
        # Create sample data
        dates = pd.date_range('2023-01-01', periods=24, freq='M')
        sample_data = pd.DataFrame({
            'month': dates,
            'SalesReceiptLineQuantity': np.random.randint(10, 100, 24),
            'SalesReceiptLineAmount': np.random.uniform(100, 1000, 24)
        })
        
        # Test AdvancedForecastEngine with sample data
        afe = AdvancedForecastEngine(forecast_period=6)
        
        # Convert sample data to expected format
        test_data = pd.DataFrame({
            'SalesReceiptLineItemRefFullName': ['Test Item'] * 24,
            'SalesReceiptLineQuantity': sample_data['SalesReceiptLineQuantity'],
            'SalesReceiptLineAmount': sample_data['SalesReceiptLineAmount'],
            'year': [2023] * 24
        })
        
        # Test linear forecast
        results = afe.generate_forecast(test_data, method=ForecastMethod.LINEAR)
        print(f"✅ Linear forecast generated: {len(results)} results")
        
        # Test all methods
        all_results = afe.generate_forecast(test_data, method=ForecastMethod.ALL)
        print(f"✅ All methods forecast generated: {len(all_results)} results")
        
        return True
    except Exception as e:
        print(f"❌ Forecasting methods test failed: {e}")
        return False

def test_gui_components():
    """Test GUI components (without actually launching GUI)"""
    print("\n🖥️ Testing GUI components...")
    
    try:
        # Test that GUI classes can be instantiated (without showing window)
        import tkinter as tk
        
        # Test ForecastingGUI
        root1 = tk.Tk()
        root1.withdraw()  # Hide window
        fg = ForecastingGUI(root1)
        print("✅ ForecastingGUI instantiated successfully")
        root1.destroy()
        
        # Test EnhancedForecastGUI
        root2 = tk.Tk()
        root2.withdraw()  # Hide window
        efg = EnhancedForecastGUI(root2)
        print("✅ EnhancedForecastGUI instantiated successfully")
        root2.destroy()
        
        return True
    except Exception as e:
        print(f"❌ GUI components test failed: {e}")
        return False

def test_export_functionality():
    """Test export functionality"""
    print("\n📤 Testing export functionality...")
    
    try:
        # Test forecast export
        afe = AdvancedForecastEngine()
        
        # Create sample results
        sample_results = [
            ForecastResult(
                item_name="Test Item 1",
                forecast_periods=12,
                quantities=[10, 12, 15, 18, 20, 22],
                amounts=[100, 120, 150, 180, 200, 220],
                confidence=0.85,
                method="linear",
                abc_class="A",
                total_value=970,
                trend_direction="increasing"
            ),
            ForecastResult(
                item_name="Test Item 2",
                forecast_periods=12,
                quantities=[5, 6, 7, 8, 9, 10],
                amounts=[50, 60, 70, 80, 90, 100],
                confidence=0.75,
                method="seasonal",
                abc_class="B",
                total_value=450,
                trend_direction="stable"
            )
        ]
        
        # Test export
        export_file = "test_forecast_export.xlsx"
        afe.export_results(sample_results, export_file)
        
        if Path(export_file).exists():
            print("✅ Forecast export functionality works")
            # Clean up
            Path(export_file).unlink()
        else:
            print("❌ Forecast export file not created")
            return False
        
        return True
    except Exception as e:
        print(f"❌ Export functionality test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Starting comprehensive forecasting system test...")
    print("=" * 60)
    
    tests = [
        ("Imports", test_imports),
        ("Data Manager", test_data_manager),
        ("Forecast Engine", test_forecast_engine),
        ("Pricing Analyzer", test_pricing_analyzer),
        ("Forecast Methods", test_forecast_methods),
        ("GUI Components", test_gui_components),
        ("Export Functionality", test_export_functionality)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        try:
            if test_func():
                passed += 1
                print(f"✅ {test_name} test PASSED")
            else:
                print(f"❌ {test_name} test FAILED")
        except Exception as e:
            print(f"❌ {test_name} test FAILED with exception: {e}")
    
    print("\n" + "=" * 60)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The forecasting system is ready to use.")
        print("\n📋 Available components:")
        print("  • DataManager - Efficient data loading and caching")
        print("  • ForecastEngine - Basic forecasting functionality")
        print("  • AdvancedForecastEngine - Enhanced forecasting with multiple methods")
        print("  • PricingAnalyzer - Intelligent pricing recommendations")
        print("  • ForecastingGUI - User-friendly interface")
        print("  • EnhancedForecastGUI - Advanced interface with pricing analysis")
        print("\n🚀 To run the system:")
        print("  • Basic GUI: python forecast_gui.py")
        print("  • Enhanced GUI: python enhanced_gui.py")
        print("  • Direct testing: python forecast_engine.py")
    else:
        print("⚠️ Some tests failed. Please check the errors above.")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 