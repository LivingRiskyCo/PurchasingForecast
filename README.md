# Advanced Sales Forecasting System

A comprehensive Python-based forecasting system for sales and inventory management, featuring multiple forecasting algorithms, pricing analysis, and user-friendly GUIs.

## 🚀 Features

### Core Components
- **DataManager**: Efficient data loading and caching for large Excel files
- **ForecastEngine**: Basic forecasting functionality with trend analysis
- **AdvancedForecastEngine**: Enhanced forecasting with multiple algorithms
- **PricingAnalyzer**: Intelligent pricing recommendations with ABC analysis
- **ForecastingGUI**: User-friendly interface for basic forecasting
- **EnhancedForecastGUI**: Advanced interface with pricing analysis

### Forecasting Methods
- **Linear Regression**: Trend-based forecasting
- **Seasonal Analysis**: Pattern-based seasonal forecasting
- **Moving Average**: Smooth trend forecasting
- **Exponential Smoothing**: Adaptive forecasting
- **Random Forest**: Machine learning-based forecasting

### Analysis Features
- **ABC Classification**: Automatic item categorization
- **Trend Analysis**: Growth and volatility analysis
- **Vendor Performance**: Comprehensive vendor analysis
- **Inventory Recommendations**: Smart reorder suggestions
- **Pricing Optimization**: Cost-based pricing recommendations

## 📋 Requirements

```bash
pip install -r requirements.txt
```

### Dependencies
- pandas >= 1.3.0
- numpy >= 1.21.0
- matplotlib >= 3.4.0
- seaborn >= 0.11.0
- scikit-learn >= 1.0.0
- openpyxl >= 3.0.0
- tkinter (usually included with Python)

## 🏃‍♂️ Quick Start

### 1. Basic Forecasting
```python
from data_manager import DataManager
from forecast_engine import ForecastEngine

# Initialize components
dm = DataManager()
fe = ForecastEngine(dm)

# Load data
sales_data = dm.load_sales_data_by_year_incremental("your_file.xlsm", start_year=2018)

# Generate forecast
forecast = fe.generate_forecast(sales_data, forecast_periods=12, method='all')
```

### 2. Advanced Forecasting
```python
from forecast_engine import AdvancedForecastEngine, ForecastMethod

# Initialize advanced engine
afe = AdvancedForecastEngine(forecast_period=30, alpha=0.3)

# Generate forecasts with multiple methods
results = afe.generate_forecast(sales_data, method=ForecastMethod.ALL)

# Export results
afe.export_results(results, "forecast_results.xlsx")
```

### 3. Pricing Analysis
```python
from pricing_analyzer import PricingAnalyzer

# Initialize pricing analyzer
pa = PricingAnalyzer()

# Generate pricing recommendations
recommendations = pa.generate_pricing_report(sales_data, inventory_data, abc_classification)

# Export pricing report
pa.export_pricing_report(recommendations, "pricing_report.xlsx")
```

## 🖥️ GUI Applications

### Basic Forecasting GUI
```bash
python forecast_gui.py
```
Features:
- Data loading and caching
- Trend analysis with charts
- Multiple forecasting methods
- Vendor performance analysis
- Inventory recommendations

### Enhanced Forecasting GUI
```bash
python enhanced_gui.py
```
Features:
- All basic features plus:
- Pricing analysis and recommendations
- ABC classification
- Advanced analytics dashboard
- Export functionality

## 📊 Data Structure

### Expected Excel File Structure
- **SalesReceiptLine**: Sales transaction data
- **InvoiceLine**: Invoice data
- **InventoryItem**: Inventory and cost data

### Key Columns
- `SalesReceiptLineItemRefFullName`: Item names
- `SalesReceiptLineQuantity`: Quantities sold
- `SalesReceiptLineAmount`: Sales amounts
- `TxnDate` or `Date`: Transaction dates
- `PrefVendorRefFullName`: Vendor information

## 🔧 Configuration

### Forecast Engine Settings
```python
# Basic engine
fe = ForecastEngine(data_manager)

# Advanced engine with custom settings
afe = AdvancedForecastEngine(
    forecast_period=30,  # Number of periods to forecast
    alpha=0.3           # Smoothing parameter for exponential smoothing
)
```

### Pricing Analyzer Settings
```python
# Default pricing tiers
pricing_tiers = {
    'A': PricingTier('Premium', 0.40, 0.25, 0.35, 0.50),
    'B': PricingTier('Standard', 0.30, 0.20, 0.28, 0.40),
    'C': PricingTier('Economy', 0.20, 0.15, 0.22, 0.30)
}
```

## 📈 Usage Examples

### 1. Vendor Analysis
```python
# Analyze specific vendor performance
vendor_analysis = fe.analyze_vendor_performance(sales_data, "Vendor Name")
print(f"Total Sales: ${vendor_analysis['total_sales']:,.2f}")
print(f"Unique Items: {vendor_analysis['unique_items']}")
```

### 2. Inventory Recommendations
```python
# Generate inventory recommendations
recommendations = fe.generate_inventory_recommendations(sales_data, inventory_data)
print(f"High Priority Items: {len(recommendations['high_priority'])}")
print(f"Medium Priority Items: {len(recommendations['medium_priority'])}")
```

### 3. Trend Analysis
```python
# Analyze sales trends
trends = fe.analyze_sales_trends(sales_data)
print(f"Trend Direction: {trends['trends']['trend_direction']}")
print(f"Growth Rate: {trends['trends']['quantity_growth_pct']:.1f}%")
```

## 🧪 Testing

Run the comprehensive test suite:
```bash
python test_complete_system.py
```

This will test:
- All imports and dependencies
- Data manager functionality
- Forecast engine methods
- Pricing analyzer
- GUI components
- Export functionality

## 📁 File Structure

```
python_forecasting_system/
├── data_manager.py          # Data loading and caching
├── forecast_engine.py       # Core forecasting engine
├── pricing_analyzer.py      # Pricing analysis
├── forecast_gui.py          # Basic GUI
├── enhanced_gui.py          # Advanced GUI
├── test_complete_system.py  # Comprehensive tests
├── requirements.txt         # Dependencies
├── README.md               # This file
└── cache/                  # Cached data files
```

## 🔍 Troubleshooting

### Common Issues

1. **Import Errors**: Ensure all dependencies are installed
   ```bash
   pip install -r requirements.txt
   ```

2. **Memory Issues**: Use incremental loading for large files
   ```python
   sales_data = dm.load_sales_data_by_year_incremental(file_path, start_year=2018)
   ```

3. **GUI Not Starting**: Check tkinter installation
   ```python
   import tkinter as tk
   root = tk.Tk()
   root.destroy()
   ```

4. **Forecast Errors**: Ensure sufficient historical data (minimum 3 periods)

### Performance Tips

- Use caching for large datasets
- Load data incrementally by year
- Use specific vendors/items for focused analysis
- Export results to avoid recomputation

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Run the test suite: `python test_complete_system.py`
3. Review the example code in each module

## 🎯 Advanced Usage

### Custom Forecasting Methods
```python
class CustomForecastEngine(AdvancedForecastEngine):
    def _custom_forecast(self, ts_data, periods):
        # Implement custom forecasting logic
        pass
```

### Custom Pricing Strategies
```python
class CustomPricingAnalyzer(PricingAnalyzer):
    def calculate_optimal_pricing(self, item_name, item_data, cost_analysis, abc_class):
        # Implement custom pricing logic
        pass
```

## 📈 Performance Metrics

The system provides various performance metrics:
- **Forecast Accuracy**: R-squared values for each method
- **Confidence Intervals**: Statistical confidence in predictions
- **ABC Classification**: Item importance categorization
- **Growth Analysis**: Month-over-month growth rates
- **Volatility Analysis**: Demand variability measures

## 🔄 Updates and Maintenance

- Regular data updates maintain forecast accuracy
- Cache files are automatically managed
- Export functionality preserves analysis results
- GUI provides real-time feedback on operations

---

**🎉 The forecasting system is now complete and ready for production use!** 