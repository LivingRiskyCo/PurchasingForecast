# Payment Terms Integration in Purchase Orders Tab

## Summary

Added payment terms display and export functionality to the Purchase Orders tab by integrating with the Vendor worksheet's `TermsRefFullName` column (column 56).

## Changes Made

### 1. Data Manager Updates (`data_manager.py`)

Added new method `load_vendor_data()` to load vendor information from the Vendor worksheet:

```python
def load_vendor_data(self, excel_file: str) -> Dict[str, Dict]:
    """Load vendor data from Vendor worksheet including payment terms"""
    # Load Vendor worksheet
    vendor_data = pd.read_excel(excel_file, sheet_name='Vendor')
    
    # Convert to dictionary format
    vendors = {}
    for _, row in vendor_data.iterrows():
        vendor_name = str(row.get('Name', ''))
        if vendor_name:
            vendors[vendor_name] = {
                'name': vendor_name,
                'company_name': str(row.get('CompanyName', '')),
                'phone': str(row.get('Phone', '')),
                'email': str(row.get('Email', '')),
                'terms': str(row.get('TermsRefFullName', '')),  # Payment terms from column 56
                'is_active': bool(row.get('IsActive', True))
            }
    
    return vendors
```

### 2. Enhanced GUI Updates (`enhanced_gui.py`)

#### Added Vendor Information Display
- New "Vendor Information" frame in the Purchase Orders tab
- Displays vendor name, payment terms, and company name
- Updates automatically when vendor selection changes

```python
# Vendor Information frame (including payment terms)
po_vendor_info_frame = ttk.LabelFrame(po_frame, text="Vendor Information", padding="10")
po_vendor_info_frame.grid(row=4, column=0, sticky=(tk.W, tk.E), pady=(10, 0))

# Vendor details labels
self.po_vendor_name_label = ttk.Label(po_vendor_info_frame, text="Vendor: Not Selected")
self.po_vendor_terms_label = ttk.Label(po_vendor_info_frame, text="Payment Terms: -")
self.po_vendor_company_label = ttk.Label(po_vendor_info_frame, text="Company: -")
```

#### Added Vendor Information Update Methods
- `update_vendor_info_display(vendor_name)`: Loads and displays vendor information
- `clear_vendor_info_display()`: Clears vendor information when no vendor is selected

#### Enhanced Export Functionality
- Export now includes vendor information columns:
  - Vendor name
  - Payment Terms
  - Company name
- Payment terms are automatically included in exported Excel files

### 3. Test Script (`test_vendor_payment_terms.py`)

Created test script to verify:
- Vendor data loading from Vendor worksheet
- Payment terms extraction from `TermsRefFullName` column
- Worksheet structure validation

## Features

### 1. **Real-time Payment Terms Display**
- Payment terms are displayed immediately when a vendor is selected
- Shows the exact terms from the Vendor worksheet's `TermsRefFullName` column
- Handles missing or invalid data gracefully

### 2. **Enhanced Vendor Information**
- Vendor name
- Payment terms (from TermsRefFullName)
- Company name
- Phone and email (available in data but not displayed in GUI)

### 3. **Export Integration**
- Payment terms are automatically included in exported purchase order forecasts
- Vendor information is preserved in Excel exports
- Maintains all existing export functionality

### 4. **Caching Support**
- Vendor data is cached for performance
- Automatic cache invalidation when Excel file changes
- Efficient data loading for large vendor lists

## Usage

### 1. **Viewing Payment Terms**
1. Navigate to the "Purchase Orders" tab
2. Select a vendor from the dropdown
3. Payment terms will automatically display in the "Vendor Information" section

### 2. **Exporting with Payment Terms**
1. Generate a purchase order forecast for a specific vendor
2. Click "Export Purchase Order" button
3. The exported Excel file will include:
   - Vendor name
   - Payment terms
   - Company name
   - All forecast and inventory data

### 3. **Testing**
Run the test script to verify functionality:
```bash
python test_vendor_payment_terms.py
```

## Data Source

The payment terms are sourced from:
- **Worksheet**: Vendor
- **Column**: TermsRefFullName (column 56)
- **Data Type**: String (payment terms description)

## Benefits

1. **Complete Purchase Order Information**: Users can now see payment terms when planning purchases
2. **Export Compliance**: Payment terms are included in exported data for external systems
3. **Vendor Management**: Better visibility into vendor payment arrangements
4. **Data Consistency**: Payment terms are sourced directly from the authoritative Vendor worksheet

## Technical Details

### Data Flow
1. User selects vendor in Purchase Orders tab
2. `on_po_vendor_selection_change()` is triggered
3. `update_vendor_info_display()` loads vendor data from cache or Excel
4. Vendor information labels are updated with payment terms
5. Export functionality includes payment terms in Excel output

### Error Handling
- Graceful fallback if Vendor worksheet is missing
- Default values for missing payment terms
- User-friendly error messages
- Debug logging for troubleshooting

### Performance
- Vendor data is cached after first load
- Efficient column mapping for Excel reading
- Minimal memory footprint for vendor information

## Future Enhancements

Potential improvements could include:
1. **Payment Terms Validation**: Check for valid payment term formats
2. **Terms History**: Track changes in payment terms over time
3. **Terms Analysis**: Analyze payment terms impact on cash flow
4. **Bulk Export**: Export payment terms for multiple vendors
5. **Terms Comparison**: Compare payment terms across vendors

The integration maintains backward compatibility while adding valuable payment terms functionality to the purchase order workflow.

