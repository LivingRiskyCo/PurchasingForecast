# Active Items Filter and Days On Hand Calculation Fixes

## Summary of Changes

This document outlines the changes made to address two key issues:

1. **Added "Active Items Only" checkbox** to filter forecasts to only include active inventory items
2. **Fixed days on hand calculation** to use historical average daily sales instead of forecast quantities

## Changes Made

### 1. Active Items Filter Implementation

#### Files Modified:
- `forecast_gui.py` - Added checkbox to basic GUI
- `enhanced_gui.py` - Added checkbox to enhanced GUI  
- `forecast_engine.py` - Updated both ForecastEngine and AdvancedForecastEngine

#### Changes in `forecast_gui.py`:
```python
# Added checkbox in setup_forecast_tab()
self.active_items_only_var = tk.BooleanVar(value=True)
ttk.Checkbutton(method_frame, text="Active Items Only", 
               variable=self.active_items_only_var).pack(side='left', padx=10)

# Updated generate_forecast() to pass parameter
forecast = self.fe.generate_forecast(
    self.sales_data,
    forecast_periods=self.periods_var.get(),
    vendor=vendor,
    method=self.method_var.get(),
    active_items_only=self.active_items_only_var.get()  # NEW
)
```

#### Changes in `enhanced_gui.py`:
```python
# Added checkbox in create_forecast_tab()
self.active_items_only_var = tk.BooleanVar(value=True)
active_items_check = ttk.Checkbutton(params_frame, text="Active Items Only", 
                                   variable=self.active_items_only_var)

# Updated both generate_forecast() and generate_forecast_all_items()
self.forecast_results = self.forecast_engine.generate_forecast(
    sales_data=self.sales_data,
    items=vendor_inventory,
    method=method,
    progress_callback=update_progress,
    active_items_only=self.active_items_only_var.get()  # NEW
)
```

#### Changes in `forecast_engine.py`:
```python
# Updated ForecastEngine.generate_forecast()
def generate_forecast(self, sales_data: pd.DataFrame, forecast_periods: int = 12, 
                     item_name: str = None, vendor: str = None, 
                     method: str = 'linear', active_items_only: bool = True) -> Dict:

# Added filtering logic
if active_items_only and self.dm.inventory_data is not None:
    active_items = []
    for item_name, item_data in self.dm.inventory_data.items():
        if item_data.get('is_active', True):  # Default to True if not specified
            active_items.append(item_name)
    
    if active_items:
        mask = filtered_data[item_column].isin(active_items)
        filtered_data = filtered_data[mask].copy()

# Updated AdvancedForecastEngine.generate_forecast()
def generate_forecast(self, sales_data: pd.DataFrame, items: pd.DataFrame = None, 
                     method: ForecastMethod = ForecastMethod.WEIGHTED_AVERAGE,
                     progress_callback=None, active_items_only: bool = True) -> List[ForecastResult]:

# Added filtering logic
if active_items_only and items is not None:
    active_items = []
    for _, row in items.iterrows():
        item_name = row.get('full_name', row.get('sku', row.get('item_name', '')))
        is_active = row.get('is_active', True)
        if is_active:
            active_items.append(str(item_name))
    
    if active_items:
        unique_items = [item for item in unique_items if str(item) in active_items]
```

### 2. Days On Hand Calculation Fix

#### Problem:
The days on hand calculation was using forecast quantities (`result.quantities[0]`) instead of historical average daily sales, which led to inflated days on hand values.

#### Solution:
Created a new method `_calculate_avg_daily_sales()` that calculates the actual historical average daily sales from sales data.

#### New Method in `enhanced_gui.py`:
```python
def _calculate_avg_daily_sales(self, item_name):
    """Calculate average daily sales from historical data"""
    if self.sales_data is None or item_name is None:
        return 0
    
    # Find the item column in sales data
    item_column = None
    for col in ['ItemRefFullName', 'SalesReceiptLineItemRefFullName', 'InvoiceLineItemRefFullName', 'item_name']:
        if col in self.sales_data.columns:
            item_column = col
            break
    
    if item_column is None:
        return 0
    
    # Filter sales data for this item
    item_sales = self.sales_data[self.sales_data[item_column] == item_name]
    
    if len(item_sales) == 0:
        return 0
    
    # Find quantity column
    qty_column = None
    for col in ['SalesReceiptLineQuantity', 'InvoiceLineQuantity', 'Quantity', 'quantity']:
        if col in item_sales.columns:
            qty_column = col
            break
    
    if qty_column is None:
        total_quantity = len(item_sales)  # Count transactions as quantity of 1
    else:
        total_quantity = item_sales[qty_column].sum()
    
    # Find date column and calculate date range
    date_column = None
    for col in ['TxnDate', 'date', 'transaction_date']:
        if col in item_sales.columns:
            date_column = col
            break
    
    if date_column is None:
        days = 365  # Assume 365 days if no date column
    else:
        try:
            item_sales[date_column] = pd.to_datetime(item_sales[date_column], errors='coerce')
            item_sales = item_sales.dropna(subset=[date_column])
            
            if len(item_sales) == 0:
                return 0
            
            min_date = item_sales[date_column].min()
            max_date = item_sales[date_column].max()
            days = (max_date - min_date).days + 1
            days = max(days, 30)  # Minimum 30 days
        except:
            days = 365
    
    # Calculate average daily sales
    avg_daily_sales = total_quantity / days
    return avg_daily_sales
```

#### Updated Usage:
```python
# OLD (incorrect):
avg_daily_sales = result.quantities[0] if result.quantities else 0

# NEW (correct):
avg_daily_sales = self._calculate_avg_daily_sales(item_name)
```

## Files Updated:

1. **forecast_gui.py** - Added active items checkbox and parameter passing
2. **enhanced_gui.py** - Added active items checkbox, parameter passing, and new avg daily sales calculation
3. **forecast_engine.py** - Updated both forecast engines to support active items filtering
4. **test_active_items_forecast.py** - New test script to verify functionality

## Benefits:

1. **Active Items Filter**: Users can now choose to only include active inventory items in forecasts, reducing noise from discontinued items
2. **Accurate Days On Hand**: Days on hand calculation now reflects actual historical sales patterns rather than forecast values
3. **Better Inventory Planning**: More accurate days on hand values lead to better reorder recommendations

## Testing:

Run the test script to verify functionality:
```bash
python test_active_items_forecast.py
```

## Usage:

1. **Active Items Filter**: Check the "Active Items Only" checkbox in either GUI to filter forecasts
2. **Days On Hand**: The calculation now automatically uses historical data for more accurate results

The changes maintain backward compatibility while adding the new functionality.
