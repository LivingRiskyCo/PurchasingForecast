#!/usr/bin/env python3
"""
Data Manager for efficient handling of large Excel files
"""

import pandas as pd
import json
import pickle
from pathlib import Path
import sqlite3
from typing import Dict, List, Optional
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class DataManager:
    """
    Efficient data manager for large Excel files with caching and database options
    """
    
    def __init__(self, cache_dir: str = "cache"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
        self.db_path = self.cache_dir / "forecast_data.db"
        
    def get_available_vendors(self, excel_file: str) -> List[str]:
        """
        Get list of available vendors from inventory data
        """
        try:
            # Try different possible sheet names
            sheet_names = ['InventoryItem', 'Item', 'Items', 'Inventory']
            vendor_columns = ['PrefVendorRefFullName', 'VendorRefFullName', 'Vendor', 'PreferredVendor']
            
            for sheet_name in sheet_names:
                try:
                    inv_data = pd.read_excel(excel_file, sheet_name=sheet_name)
                    
                    # Try different vendor column names
                    for vendor_col in vendor_columns:
                        if vendor_col in inv_data.columns:
                            vendors = inv_data[vendor_col].dropna().unique().tolist()
                            if vendors:
                                logger.info(f"Found {len(vendors)} vendors in {sheet_name}.{vendor_col}")
                                return sorted(vendors)
                    
                    # If no vendor column found, try to find any column with 'vendor' in the name
                    vendor_cols = [col for col in inv_data.columns if 'vendor' in col.lower()]
                    if vendor_cols:
                        vendors = inv_data[vendor_cols[0]].dropna().unique().tolist()
                        if vendors:
                            logger.info(f"Found {len(vendors)} vendors in {sheet_name}.{vendor_cols[0]}")
                            return sorted(vendors)
                            
                except Exception as e:
                    logger.debug(f"Could not read sheet {sheet_name}: {e}")
                    continue
            
            # If no vendors found in inventory, try to extract from sales data
            logger.info("No vendors found in inventory data, trying sales data...")
            try:
                sales_sheets = ['SalesReceiptLine', 'InvoiceLine', 'Sales']
                for sheet_name in sales_sheets:
                    try:
                        sales_data = pd.read_excel(excel_file, sheet_name=sheet_name)
                        vendor_cols = [col for col in sales_data.columns if 'vendor' in col.lower()]
                        if vendor_cols:
                            vendors = sales_data[vendor_cols[0]].dropna().unique().tolist()
                            if vendors:
                                logger.info(f"Found {len(vendors)} vendors in {sheet_name}.{vendor_cols[0]}")
                                return sorted(vendors)
                    except Exception as e:
                        logger.debug(f"Could not read sales sheet {sheet_name}: {e}")
                        continue
                        
            except Exception as e:
                logger.debug(f"Error extracting vendors from sales data: {e}")
            
            # If still no vendors found, return sample vendors for testing
            logger.warning("No vendors found in any sheet, returning sample vendors for testing")
            return ["Sample Vendor 1", "Sample Vendor 2", "Sample Vendor 3"]
            
        except Exception as e:
            logger.error(f"Error getting vendors: {e}")
            return ["Sample Vendor 1", "Sample Vendor 2", "Sample Vendor 3"]
    
    def load_all_sales_data_by_year(self, excel_file: str, start_year: int = 2018) -> pd.DataFrame:
        """
        Load ALL sales data by year to capture complete historical dataset
        """
        current_year = datetime.now().year
        cache_file = self.cache_dir / f"all_sales_data_{start_year}_to_{current_year}_{Path(excel_file).name.replace('.xlsm', '').replace('.xlsx', '')}.pkl"
        
        # Check if cached data exists
        if cache_file.exists():
            logger.info(f"Loading cached complete sales data from {start_year} to {current_year}...")
            with open(cache_file, 'rb') as f:
                return pickle.load(f)
        
        logger.info(f"Loading ALL sales data from {start_year} to {current_year} (this may take a while)...")
        
        all_sales_data = []
        
        # Load SalesReceiptLine data by year
        logger.info("Loading SalesReceipt data by year...")
        for year in range(start_year, current_year + 1):
            try:
                # Read all data and filter by year
                sr_data = pd.read_excel(excel_file, sheet_name='SalesReceiptLine')
                # Convert date columns to datetime if they exist
                date_columns = [col for col in sr_data.columns if 'Date' in col or 'TxnDate' in col]
                if date_columns:
                    for col in date_columns:
                        sr_data[col] = pd.to_datetime(sr_data[col], errors='coerce')
                    # Filter by year
                    year_data = sr_data[sr_data[date_columns[0]].dt.year == year].copy()
                    if len(year_data) > 0:
                        year_data['source'] = 'SalesReceipt'
                        year_data['year'] = year
                        all_sales_data.append(year_data)
                        logger.info(f"  {year}: {len(year_data)} SalesReceipt records")
            except Exception as e:
                logger.warning(f"Error loading SalesReceipt data for {year}: {e}")
        
        # Load InvoiceLine data by year
        logger.info("Loading Invoice data by year...")
        for year in range(start_year, current_year + 1):
            try:
                # Read all data and filter by year
                inv_data = pd.read_excel(excel_file, sheet_name='InvoiceLine')
                # Convert date columns to datetime if they exist
                date_columns = [col for col in inv_data.columns if 'Date' in col or 'TxnDate' in col]
                if date_columns:
                    for col in date_columns:
                        inv_data[col] = pd.to_datetime(inv_data[col], errors='coerce')
                    # Filter by year
                    year_data = inv_data[inv_data[date_columns[0]].dt.year == year].copy()
                    if len(year_data) > 0:
                        year_data['source'] = 'Invoice'
                        year_data['year'] = year
                        all_sales_data.append(year_data)
                        logger.info(f"  {year}: {len(year_data)} Invoice records")
            except Exception as e:
                logger.warning(f"Error loading Invoice data for {year}: {e}")
        
        # Combine all data
        if all_sales_data:
            combined_data = pd.concat(all_sales_data, ignore_index=True)
            logger.info(f"Total sales records loaded: {len(combined_data)}")
        else:
            combined_data = pd.DataFrame()
            logger.warning("No sales data found")
        
        # Cache the complete dataset
        with open(cache_file, 'wb') as f:
            pickle.dump(combined_data, f)
        
        logger.info(f"Loaded and cached complete sales dataset: {len(combined_data)} records")
        return combined_data
    
    def load_sales_data_by_vendor_and_year(self, excel_file: str, vendor: str, start_year: int = 2018) -> pd.DataFrame:
        """
        Load ALL sales data for a specific vendor by year
        """
        current_year = datetime.now().year
        cache_file = self.cache_dir / f"vendor_sales_data_{vendor}_{start_year}_to_{current_year}_{Path(excel_file).name.replace('.xlsm', '').replace('.xlsx', '')}.pkl"
        
        # Check if cached data exists
        if cache_file.exists():
            logger.info(f"Loading cached vendor sales data for {vendor} from {start_year} to {current_year}...")
            with open(cache_file, 'rb') as f:
                return pickle.load(f)
        
        logger.info(f"Loading ALL sales data for vendor {vendor} from {start_year} to {current_year}...")
        
        # Load inventory data to get items for this vendor
        inv_data = pd.read_excel(excel_file, sheet_name='InventoryItem')
        vendor_items = inv_data[inv_data['PrefVendorRefFullName'] == vendor]['FullName'].tolist()
        
        if not vendor_items:
            logger.warning(f"No items found for vendor: {vendor}")
            return pd.DataFrame()
        
        all_vendor_sales = []
        
        # Load SalesReceiptLine data by year for vendor
        for year in range(start_year, current_year + 1):
            try:
                sr_data = pd.read_excel(excel_file, sheet_name='SalesReceiptLine')
                # Filter for vendor items
                vendor_sr_data = sr_data[sr_data['SalesReceiptLineItemRefFullName'].isin(vendor_items)].copy()
                
                # Filter by year if date column exists
                date_columns = [col for col in vendor_sr_data.columns if 'Date' in col or 'TxnDate' in col]
                if date_columns and len(vendor_sr_data) > 0:
                    for col in date_columns:
                        vendor_sr_data[col] = pd.to_datetime(vendor_sr_data[col], errors='coerce')
                    year_data = vendor_sr_data[vendor_sr_data[date_columns[0]].dt.year == year].copy()
                    if len(year_data) > 0:
                        year_data['source'] = 'SalesReceipt'
                        year_data['year'] = year
                        all_vendor_sales.append(year_data)
                        logger.info(f"  {year}: {len(year_data)} SalesReceipt records for {vendor}")
            except Exception as e:
                logger.warning(f"Error loading SalesReceipt data for {vendor} in {year}: {e}")
        
        # Load InvoiceLine data by year for vendor
        for year in range(start_year, current_year + 1):
            try:
                inv_data = pd.read_excel(excel_file, sheet_name='InvoiceLine')
                # Filter for vendor items
                vendor_inv_data = inv_data[inv_data['InvoiceLineItemRefFullName'].isin(vendor_items)].copy()
                
                # Filter by year if date column exists
                date_columns = [col for col in vendor_inv_data.columns if 'Date' in col or 'TxnDate' in col]
                if date_columns and len(vendor_inv_data) > 0:
                    for col in date_columns:
                        vendor_inv_data[col] = pd.to_datetime(vendor_inv_data[col], errors='coerce')
                    year_data = vendor_inv_data[vendor_inv_data[date_columns[0]].dt.year == year].copy()
                    if len(year_data) > 0:
                        year_data['source'] = 'Invoice'
                        year_data['year'] = year
                        all_vendor_sales.append(year_data)
                        logger.info(f"  {year}: {len(year_data)} Invoice records for {vendor}")
            except Exception as e:
                logger.warning(f"Error loading Invoice data for {vendor} in {year}: {e}")
        
        # Combine all vendor data
        if all_vendor_sales:
            combined_data = pd.concat(all_vendor_sales, ignore_index=True)
            logger.info(f"Total vendor sales records: {len(combined_data)}")
        else:
            combined_data = pd.DataFrame()
            logger.warning(f"No sales data found for vendor: {vendor}")
        
        # Cache the vendor dataset
        with open(cache_file, 'wb') as f:
            pickle.dump(combined_data, f)
        
        logger.info(f"Loaded and cached vendor sales dataset for {vendor}: {len(combined_data)} records")
        return combined_data
    
    def load_sales_data_by_vendor(self, excel_file: str, vendor: str, max_rows: int = 10000) -> pd.DataFrame:
        """
        Load sales data for a specific vendor only
        """
        cache_file = self.cache_dir / f"sales_data_{vendor}_{Path(excel_file).name.replace('.xlsm', '').replace('.xlsx', '')}.pkl"
        
        # Check if cached data exists
        if cache_file.exists():
            logger.info(f"Loading cached sales data for vendor: {vendor}")
            with open(cache_file, 'rb') as f:
                return pickle.load(f)
        
        logger.info(f"Loading sales data for vendor: {vendor} (this may take a while)...")
        
        # Load inventory data to get items for this vendor
        inv_data = pd.read_excel(excel_file, sheet_name='InventoryItem')
        vendor_items = inv_data[inv_data['PrefVendorRefFullName'] == vendor]['FullName'].tolist()
        
        if not vendor_items:
            logger.warning(f"No items found for vendor: {vendor}")
            return pd.DataFrame()
        
        # Load sales data in chunks, filtering by vendor items
        sales_data = []
        
        # Load SalesReceiptLine with row limit
        sr_data = pd.read_excel(excel_file, sheet_name='SalesReceiptLine', nrows=max_rows)
        # Filter for vendor items
        vendor_sr_data = sr_data[sr_data['SalesReceiptLineItemRefFullName'].isin(vendor_items)].copy()
        if len(vendor_sr_data) > 0:
            vendor_sr_data['source'] = 'SalesReceipt'
            sales_data.append(vendor_sr_data)
        
        # Load InvoiceLine with row limit
        inv_data = pd.read_excel(excel_file, sheet_name='InvoiceLine', nrows=max_rows)
        # Filter for vendor items
        vendor_inv_data = inv_data[inv_data['InvoiceLineItemRefFullName'].isin(vendor_items)].copy()
        if len(vendor_inv_data) > 0:
            vendor_inv_data['source'] = 'Invoice'
            sales_data.append(vendor_inv_data)
        
        # Combine all chunks
        if sales_data:
            combined_data = pd.concat(sales_data, ignore_index=True)
        else:
            combined_data = pd.DataFrame()
        
        # Cache the data
        with open(cache_file, 'wb') as f:
            pickle.dump(combined_data, f)
        
        logger.info(f"Loaded and cached {len(combined_data)} sales records for vendor: {vendor}")
        return combined_data
    
    def load_inventory_data_by_vendor(self, excel_file: str, vendor: str) -> Dict:
        """
        Load inventory data for a specific vendor only
        """
        cache_file = self.cache_dir / f"inventory_data_{vendor}_{Path(excel_file).name.replace('.xlsm', '').replace('.xlsx', '')}.pkl"
        
        if cache_file.exists():
            logger.info(f"Loading cached inventory data for vendor: {vendor}")
            with open(cache_file, 'rb') as f:
                return pickle.load(f)
        
        logger.info(f"Loading inventory data for vendor: {vendor}...")
        inv_data = pd.read_excel(excel_file, sheet_name='InventoryItem')
        
        # Filter for vendor
        vendor_data = inv_data[inv_data['PrefVendorRefFullName'] == vendor]
        
        # Convert to dictionary format, but avoid duplicate full_name
        items = {}
        for _, row in vendor_data.iterrows():
            min_lot = row.get('CustomFieldMinLot', row.get('CustomFieldMInLot', 0))
            
            item = {
                'item_name': str(row.get('Name', '')),
                'vendor': str(row.get('PrefVendorRefFullName', '')),
                'qty_on_hand': float(row.get('QuantityOnHand', 0)),
                'qty_on_order': float(row.get('QuantityOnOrder', 0)),
                'qty_on_sales_order': float(row.get('QuantityOnSalesOrder', 0)),
                'reorder_point': float(row.get('ReorderPoint', 0)),
                'maximum': float(row.get('Maximum', 0)),
                'min_lot': float(min_lot),
                'round_to': float(row.get('CustomFieldRoundTo', 1)),
                'purchase_cost': float(row.get('PurchaseCost', 0)),
                'average_cost': float(row.get('AverageCost', 0)),
                'purchase_desc': str(row.get('PurchaseDesc', '')),
                'is_active': bool(row.get('IsActive', True))
            }
            # Use full_name as the key, but don't include it in the value
            full_name = str(row.get('FullName', ''))
            if full_name:
                items[full_name] = item
        
        # Cache the data
        with open(cache_file, 'wb') as f:
            pickle.dump(items, f)
        
        logger.info(f"Loaded and cached {len(items)} inventory items for vendor: {vendor}")
        return items
    
    def load_sales_data_efficient(self, excel_file: str, max_rows: int = 100000) -> pd.DataFrame:
        """
        Load sales data efficiently with chunking and caching
        """
        cache_file = self.cache_dir / f"sales_data_{Path(excel_file).name.replace('.xlsm', '').replace('.xlsx', '')}.pkl"
        
        # Check if cached data exists
        if cache_file.exists():
            logger.info("Loading cached sales data...")
            with open(cache_file, 'rb') as f:
                cached_data = pickle.load(f)
                logger.info(f"Loaded {len(cached_data):,} sales records from cache")
                return cached_data
        
        logger.info(f"Loading sales data from Excel (max {max_rows:,} rows per sheet)...")
        
        # Load data with row limits
        sales_data = []
        
        # Load SalesReceiptLine with row limit
        logger.info("Loading SalesReceiptLine sheet...")
        try:
            sr_data = pd.read_excel(excel_file, sheet_name='SalesReceiptLine', nrows=max_rows if max_rows < 1000000 else None)
            sr_data['source'] = 'SalesReceipt'
            logger.info(f"Loaded {len(sr_data):,} records from SalesReceiptLine")
            sales_data.append(sr_data)
        except Exception as e:
            logger.warning(f"Error loading SalesReceiptLine: {e}")
        
        # Load InvoiceLine with row limit
        logger.info("Loading InvoiceLine sheet...")
        try:
            inv_data = pd.read_excel(excel_file, sheet_name='InvoiceLine', nrows=max_rows if max_rows < 1000000 else None)
            inv_data['source'] = 'Invoice'
            logger.info(f"Loaded {len(inv_data):,} records from InvoiceLine")
            sales_data.append(inv_data)
        except Exception as e:
            logger.warning(f"Error loading InvoiceLine: {e}")
        
        # Combine all chunks
        if sales_data:
            combined_data = pd.concat(sales_data, ignore_index=True)
            
            # Ensure date column is properly formatted
            if 'TxnDate' in combined_data.columns:
                combined_data['TxnDate'] = pd.to_datetime(combined_data['TxnDate'], errors='coerce')
                logger.info(f"Date range in loaded data: {combined_data['TxnDate'].min()} to {combined_data['TxnDate'].max()}")
        else:
            combined_data = pd.DataFrame()
        
        # Cache the data
        with open(cache_file, 'wb') as f:
            pickle.dump(combined_data, f)
        
        logger.info(f"Loaded and cached {len(combined_data):,} total sales records")
        return combined_data
    
    def load_inventory_data_efficient(self, excel_file: str) -> Dict:
        """
        Load inventory data efficiently
        """
        cache_file = self.cache_dir / f"inventory_data_{Path(excel_file).name.replace('.xlsm', '').replace('.xlsx', '')}.pkl"
        
        if cache_file.exists():
            logger.info("Loading cached inventory data...")
            with open(cache_file, 'rb') as f:
                return pickle.load(f)
        
        logger.info("Loading inventory data from Excel...")
        inv_data = pd.read_excel(excel_file, sheet_name='InventoryItem')
        
        # Convert to dictionary format, but avoid duplicate full_name
        items = {}
        for _, row in inv_data.iterrows():
            min_lot = row.get('CustomFieldMinLot', row.get('CustomFieldMInLot', 0))
            
            item = {
                'item_name': str(row.get('Name', '')),
                'vendor': str(row.get('PrefVendorRefFullName', '')),
                'qty_on_hand': float(row.get('QuantityOnHand', 0)),
                'qty_on_order': float(row.get('QuantityOnOrder', 0)),
                'qty_on_sales_order': float(row.get('QuantityOnSalesOrder', 0)),
                'reorder_point': float(row.get('ReorderPoint', 0)),
                'maximum': float(row.get('Maximum', 0)),
                'min_lot': float(min_lot),
                'round_to': float(row.get('CustomFieldRoundTo', 1)),
                'purchase_cost': float(row.get('PurchaseCost', 0)),
                'average_cost': float(row.get('AverageCost', 0)),
                'purchase_desc': str(row.get('PurchaseDesc', '')),
                'is_active': bool(row.get('IsActive', True))
            }
            # Use full_name as the key, but don't include it in the value
            full_name = str(row.get('FullName', ''))
            if full_name:
                items[full_name] = item
        
        # Cache the data
        with open(cache_file, 'wb') as f:
            pickle.dump(items, f)
        
        logger.info(f"Loaded and cached {len(items)} inventory items")
        return items
    
    def create_database(self, excel_file: str):
        """
        Create SQLite database for faster access
        """
        logger.info("Creating SQLite database...")
        
        conn = sqlite3.connect(self.db_path)
        
        # Drop existing tables to ensure correct schema
        conn.execute('DROP TABLE IF EXISTS sales_data')
        conn.execute('DROP TABLE IF EXISTS inventory_data')
        
        # Create tables with proper schema
        conn.execute('''
            CREATE TABLE sales_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                txn_id TEXT,
                item_name TEXT,
                quantity REAL,
                amount REAL,
                date TEXT,
                source TEXT,
                vendor TEXT,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.execute('''
            CREATE TABLE inventory_data (
                full_name TEXT PRIMARY KEY,
                item_name TEXT,
                vendor TEXT,
                qty_on_hand REAL,
                qty_on_order REAL,
                qty_on_sales_order REAL,
                reorder_point REAL,
                maximum REAL,
                min_lot REAL,
                round_to REAL,
                purchase_cost REAL,
                average_cost REAL,
                purchase_desc TEXT,
                is_active BOOLEAN,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create indexes for faster queries
        conn.execute('CREATE INDEX IF NOT EXISTS idx_sales_item ON sales_data(item_name)')
        conn.execute('CREATE INDEX IF NOT EXISTS idx_sales_date ON sales_data(date)')
        conn.execute('CREATE INDEX IF NOT EXISTS idx_sales_vendor ON sales_data(vendor)')
        conn.execute('CREATE INDEX IF NOT EXISTS idx_inventory_vendor ON inventory_data(vendor)')
        
        # Load and store sales data
        sales_data = self.load_sales_data_efficient(excel_file, max_rows=10000000)  # Load all data
        
        # Handle item_name columns first (combine them)
        if 'SalesReceiptLineItemRefFullName' in sales_data.columns and 'InvoiceLineItemRefFullName' in sales_data.columns:
            # Create item_name column by combining both
            sales_data['item_name'] = sales_data['SalesReceiptLineItemRefFullName'].fillna(sales_data['InvoiceLineItemRefFullName'])
            # Drop the original columns
            sales_data = sales_data.drop(columns=['SalesReceiptLineItemRefFullName', 'InvoiceLineItemRefFullName'])
        elif 'SalesReceiptLineItemRefFullName' in sales_data.columns:
            sales_data = sales_data.rename(columns={'SalesReceiptLineItemRefFullName': 'item_name'})
        elif 'InvoiceLineItemRefFullName' in sales_data.columns:
            sales_data = sales_data.rename(columns={'InvoiceLineItemRefFullName': 'item_name'})
        
        # Handle quantity columns (combine them)
        if 'SalesReceiptLineQuantity' in sales_data.columns and 'InvoiceLineQuantity' in sales_data.columns:
            # Create quantity column by combining both
            sales_data['quantity'] = sales_data['SalesReceiptLineQuantity'].fillna(sales_data['InvoiceLineQuantity'])
            # Drop the original columns
            sales_data = sales_data.drop(columns=['SalesReceiptLineQuantity', 'InvoiceLineQuantity'])
        elif 'SalesReceiptLineQuantity' in sales_data.columns:
            sales_data = sales_data.rename(columns={'SalesReceiptLineQuantity': 'quantity'})
        elif 'InvoiceLineQuantity' in sales_data.columns:
            sales_data = sales_data.rename(columns={'InvoiceLineQuantity': 'quantity'})
        
        # Handle amount columns (combine them)
        if 'SalesReceiptLineAmount' in sales_data.columns and 'InvoiceLineAmount' in sales_data.columns:
            # Create amount column by combining both
            sales_data['amount'] = sales_data['SalesReceiptLineAmount'].fillna(sales_data['InvoiceLineAmount'])
            # Drop the original columns
            sales_data = sales_data.drop(columns=['SalesReceiptLineAmount', 'InvoiceLineAmount'])
        elif 'SalesReceiptLineAmount' in sales_data.columns:
            sales_data = sales_data.rename(columns={'SalesReceiptLineAmount': 'amount'})
        elif 'InvoiceLineAmount' in sales_data.columns:
            sales_data = sales_data.rename(columns={'InvoiceLineAmount': 'amount'})
        
        # Map remaining Excel column names to database schema
        sales_mapping = {
            'TxnID': 'txn_id',
            'TxnDate': 'date',
            'source': 'source'
        }
        
        # Rename remaining columns to match database schema
        for old_col, new_col in sales_mapping.items():
            if old_col in sales_data.columns:
                sales_data = sales_data.rename(columns={old_col: new_col})
        
        # Load inventory data to get vendor mapping
        inventory_data = self.load_inventory_data_efficient(excel_file)
        inventory_df = pd.DataFrame.from_dict(inventory_data, orient='index')
        
        # Create vendor mapping from inventory data
        vendor_mapping = {}
        if 'full_name' in inventory_df.columns and 'vendor' in inventory_df.columns:
            for _, row in inventory_df.iterrows():
                vendor_mapping[row['full_name']] = row['vendor']
        
        # Add vendor column by mapping from inventory data
        if 'vendor' not in sales_data.columns:
            sales_data['vendor'] = sales_data['item_name'].map(vendor_mapping).fillna('')
        
        # Ensure all required columns are present and select only the columns we want
        required_columns = ['txn_id', 'item_name', 'quantity', 'amount', 'date', 'source', 'vendor']
        for col in required_columns:
            if col not in sales_data.columns:
                sales_data[col] = None
        
        # Select only the columns we want in the database
        sales_data = sales_data[required_columns]
        
        # Add last_updated column with current timestamp
        sales_data['last_updated'] = pd.Timestamp.now()
        
        # Insert data into the existing table (don't recreate it)
        sales_data.to_sql('sales_data', conn, if_exists='append', index=False)
        
        # Load and store inventory data
        inventory_data = self.load_inventory_data_efficient(excel_file)
        inventory_df = pd.DataFrame.from_dict(inventory_data, orient='index')
        
        # Reset index to make full_name a column, but avoid duplication
        inventory_df.reset_index(inplace=True)
        inventory_df.rename(columns={'index': 'full_name'}, inplace=True)
        
        # Remove duplicate full_name column if it exists
        if 'full_name' in inventory_df.columns:
            # Keep the first full_name column (from index) and drop any duplicates
            inventory_df = inventory_df.loc[:, ~inventory_df.columns.duplicated()]
        
        # Ensure all required columns are present
        required_inventory_columns = ['full_name', 'item_name', 'vendor', 'qty_on_hand', 'qty_on_order', 
                                    'qty_on_sales_order', 'reorder_point', 'maximum', 'min_lot', 'round_to',
                                    'purchase_cost', 'average_cost', 'purchase_desc', 'is_active']
        for col in required_inventory_columns:
            if col not in inventory_df.columns:
                inventory_df[col] = None
        
        # Select only the columns we want in the database
        inventory_df = inventory_df[required_inventory_columns]
        
        # Add last_updated column with current timestamp
        inventory_df['last_updated'] = pd.Timestamp.now()
        
        # Insert data into the existing table (don't recreate it)
        inventory_df.to_sql('inventory_data', conn, if_exists='append', index=False)
        
        conn.close()
        logger.info("Database created successfully")
    
    def update_database_incremental(self, excel_file: str) -> Dict[str, int]:
        """
        Incrementally update database with new/changed data from Excel
        Returns: Dict with counts of new/updated records
        """
        logger.info("Performing incremental database update...")
        
        # Check if database exists and has tables with correct schema
        db_exists = self.db_path.exists()
        sales_table_exists = False
        inventory_table_exists = False
        
        if db_exists:
            try:
                conn = sqlite3.connect(self.db_path)
                
                # Check if sales_data table exists and has correct schema
                cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='sales_data'")
                if cursor.fetchone() is not None:
                    # Check if critical columns exist in sales_data table
                    cursor = conn.execute("PRAGMA table_info(sales_data)")
                    sales_columns = [col[1] for col in cursor.fetchall()]
                    if 'txn_id' in sales_columns and 'last_updated' in sales_columns:
                        sales_table_exists = True
                    else:
                        logger.warning(f"Sales table exists but missing critical columns. Found: {sales_columns}")
                
                # Check if inventory_data table exists and has correct schema
                cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='inventory_data'")
                if cursor.fetchone() is not None:
                    # Check if critical columns exist in inventory_data table
                    cursor = conn.execute("PRAGMA table_info(inventory_data)")
                    inventory_columns = [col[1] for col in cursor.fetchall()]
                    if 'full_name' in inventory_columns and 'last_updated' in inventory_columns:
                        inventory_table_exists = True
                    else:
                        logger.warning(f"Inventory table exists but missing critical columns. Found: {inventory_columns}")
                
                conn.close()
            except Exception as e:
                logger.warning(f"Error checking database tables: {e}")
                sales_table_exists = False
                inventory_table_exists = False
        
        tables_exist = sales_table_exists and inventory_table_exists
        
        if not db_exists or not tables_exist:
            logger.info("Database doesn't exist or has incomplete schema, creating new one...")
            self.create_database(excel_file)
            return {"sales_new": 0, "inventory_new": 0, "inventory_updated": 0}
        
        # Check if Excel file has been modified since last update
        excel_file_path = Path(excel_file)
        excel_mod_time = excel_file_path.stat().st_mtime if excel_file_path.exists() else 0
        
        # Check last update time from database
        conn = sqlite3.connect(self.db_path)
        try:
            # Get the most recent last_updated timestamp from sales_data
            cursor = conn.execute("SELECT MAX(last_updated) FROM sales_data")
            last_update_result = cursor.fetchone()
            last_update_time = 0
            
            if last_update_result and last_update_result[0]:
                try:
                    # Parse the last_updated timestamp
                    last_update_time = pd.to_datetime(last_update_result[0]).timestamp()
                except:
                    last_update_time = 0
            
            # If Excel file is newer than last update, force a full refresh
            if excel_mod_time > last_update_time:
                logger.info(f"Excel file modified ({excel_mod_time}) is newer than last update ({last_update_time}), forcing full refresh...")
                conn.close()
                self.create_database(excel_file)
                return {"sales_new": 0, "inventory_new": 0, "inventory_updated": 0}
                
        except Exception as e:
            logger.warning(f"Error checking file modification time: {e}")
        finally:
            conn.close()
        
        conn = sqlite3.connect(self.db_path)
        update_counts = {"sales_new": 0, "inventory_new": 0, "inventory_updated": 0}
        
        try:
            # Get latest sales data from Excel
            new_sales_data = self.load_sales_data_efficient(excel_file)
            
            # Handle item_name columns first (combine them)
            if 'SalesReceiptLineItemRefFullName' in new_sales_data.columns and 'InvoiceLineItemRefFullName' in new_sales_data.columns:
                # Create item_name column by combining both
                new_sales_data['item_name'] = new_sales_data['SalesReceiptLineItemRefFullName'].fillna(new_sales_data['InvoiceLineItemRefFullName'])
                # Drop the original columns
                new_sales_data = new_sales_data.drop(columns=['SalesReceiptLineItemRefFullName', 'InvoiceLineItemRefFullName'])
            elif 'SalesReceiptLineItemRefFullName' in new_sales_data.columns:
                new_sales_data = new_sales_data.rename(columns={'SalesReceiptLineItemRefFullName': 'item_name'})
            elif 'InvoiceLineItemRefFullName' in new_sales_data.columns:
                new_sales_data = new_sales_data.rename(columns={'InvoiceLineItemRefFullName': 'item_name'})
            
            # Handle quantity columns (combine them)
            if 'SalesReceiptLineQuantity' in new_sales_data.columns and 'InvoiceLineQuantity' in new_sales_data.columns:
                # Create quantity column by combining both
                new_sales_data['quantity'] = new_sales_data['SalesReceiptLineQuantity'].fillna(new_sales_data['InvoiceLineQuantity'])
                # Drop the original columns
                new_sales_data = new_sales_data.drop(columns=['SalesReceiptLineQuantity', 'InvoiceLineQuantity'])
            elif 'SalesReceiptLineQuantity' in new_sales_data.columns:
                new_sales_data = new_sales_data.rename(columns={'SalesReceiptLineQuantity': 'quantity'})
            elif 'InvoiceLineQuantity' in new_sales_data.columns:
                new_sales_data = new_sales_data.rename(columns={'InvoiceLineQuantity': 'quantity'})
            
            # Handle amount columns (combine them)
            if 'SalesReceiptLineAmount' in new_sales_data.columns and 'InvoiceLineAmount' in new_sales_data.columns:
                # Create amount column by combining both
                new_sales_data['amount'] = new_sales_data['SalesReceiptLineAmount'].fillna(new_sales_data['InvoiceLineAmount'])
                # Drop the original columns
                new_sales_data = new_sales_data.drop(columns=['SalesReceiptLineAmount', 'InvoiceLineAmount'])
            elif 'SalesReceiptLineAmount' in new_sales_data.columns:
                new_sales_data = new_sales_data.rename(columns={'SalesReceiptLineAmount': 'amount'})
            elif 'InvoiceLineAmount' in new_sales_data.columns:
                new_sales_data = new_sales_data.rename(columns={'InvoiceLineAmount': 'amount'})
            
            # Map remaining Excel column names to database schema
            sales_mapping = {
                'TxnID': 'txn_id',
                'TxnDate': 'date',
                'source': 'source'
            }
            
            # Rename remaining columns to match database schema
            for old_col, new_col in sales_mapping.items():
                if old_col in new_sales_data.columns:
                    new_sales_data = new_sales_data.rename(columns={old_col: new_col})
            
            # Load inventory data to get vendor mapping
            inventory_data = self.load_inventory_data_efficient(excel_file)
            inventory_df = pd.DataFrame.from_dict(inventory_data, orient='index')
            
            # Create vendor mapping from inventory data
            vendor_mapping = {}
            if 'full_name' in inventory_df.columns and 'vendor' in inventory_df.columns:
                for _, row in inventory_df.iterrows():
                    vendor_mapping[row['full_name']] = row['vendor']
            
            # Add vendor column by mapping from inventory data
            if 'vendor' not in new_sales_data.columns:
                new_sales_data['vendor'] = new_sales_data['item_name'].map(vendor_mapping).fillna('')
            
            # Select only the columns that exist in the database schema
            db_columns = ['txn_id', 'item_name', 'quantity', 'amount', 'date', 'source', 'vendor']
            available_columns = [col for col in db_columns if col in new_sales_data.columns]
            new_sales_data = new_sales_data[available_columns]
            
            # Check if sales_data table has any records
            sales_count = conn.execute("SELECT COUNT(*) FROM sales_data").fetchone()[0]
            
            if sales_count > 0:
                # Get existing sales data from database (only select columns that exist)
                existing_sales = pd.read_sql_query("SELECT txn_id, item_name, quantity, amount, date, source, vendor FROM sales_data", conn)
                
                # Create composite key for comparison
                existing_sales['composite_key'] = existing_sales['txn_id'] + '|' + existing_sales['item_name']
                new_sales_data['composite_key'] = new_sales_data['txn_id'] + '|' + new_sales_data['item_name']
                
                # Find records that don't exist in database
                new_records = new_sales_data[~new_sales_data['composite_key'].isin(existing_sales['composite_key'])]
                update_counts["sales_new"] = len(new_records)
                
                if len(new_records) > 0:
                    # Remove composite key before inserting
                    new_records = new_records.drop(columns=['composite_key'])
                    # Add last_updated column with current timestamp
                    new_records['last_updated'] = pd.Timestamp.now()
                    # Insert new records
                    new_records.to_sql('sales_data', conn, if_exists='append', index=False)
                    logger.info(f"Added {len(new_records)} new sales records")
            else:
                # Database is empty, insert all records
                # Add last_updated column with current timestamp
                new_sales_data['last_updated'] = pd.Timestamp.now()
                new_sales_data.to_sql('sales_data', conn, if_exists='replace', index=False)
                update_counts["sales_new"] = len(new_sales_data)
                logger.info(f"Added {len(new_sales_data)} sales records (initial load)")
            
            # Update inventory data
            new_inventory_data = self.load_inventory_data_efficient(excel_file)
            
            # Check if inventory_data table exists and has records
            try:
                inventory_count = conn.execute("SELECT COUNT(*) FROM inventory_data").fetchone()[0]
                existing_inventory = pd.read_sql_query("SELECT full_name FROM inventory_data", conn)
            except Exception as e:
                logger.warning(f"Error checking inventory table: {e}")
                inventory_count = 0
                existing_inventory = pd.DataFrame(columns=['full_name'])
            
            for item_name, item_data in new_inventory_data.items():
                if inventory_count > 0 and item_name in existing_inventory['full_name'].values:
                    # Update existing record
                    conn.execute('''
                        UPDATE inventory_data SET
                            item_name = ?, vendor = ?, qty_on_hand = ?, qty_on_order = ?,
                            qty_on_sales_order = ?, reorder_point = ?, maximum = ?,
                            min_lot = ?, round_to = ?, purchase_cost = ?, average_cost = ?,
                            purchase_desc = ?, is_active = ?, last_updated = CURRENT_TIMESTAMP
                        WHERE full_name = ?
                    ''', (
                        item_data['item_name'], item_data['vendor'], item_data['qty_on_hand'],
                        item_data['qty_on_order'], item_data['qty_on_sales_order'],
                        item_data['reorder_point'], item_data['maximum'], item_data['min_lot'],
                        item_data['round_to'], item_data['purchase_cost'], item_data['average_cost'],
                        item_data['purchase_desc'], item_data['is_active'], item_name
                    ))
                    update_counts["inventory_updated"] += 1
                else:
                    # Insert new record
                    conn.execute('''
                        INSERT INTO inventory_data (
                            full_name, item_name, vendor, qty_on_hand, qty_on_order,
                            qty_on_sales_order, reorder_point, maximum, min_lot, round_to,
                            purchase_cost, average_cost, purchase_desc, is_active
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        item_name, item_data['item_name'], item_data['vendor'],
                        item_data['qty_on_hand'], item_data['qty_on_order'],
                        item_data['qty_on_sales_order'], item_data['reorder_point'],
                        item_data['maximum'], item_data['min_lot'], item_data['round_to'],
                        item_data['purchase_cost'], item_data['average_cost'],
                        item_data['purchase_desc'], item_data['is_active']
                    ))
                    update_counts["inventory_new"] += 1
            
            conn.commit()
            logger.info(f"Incremental update complete: {update_counts}")
            
        except Exception as e:
            conn.rollback()
            logger.error(f"Error during incremental update: {e}")
            raise
        finally:
            conn.close()
        
        return update_counts
    
    def get_sales_data_from_db(self, vendor: str = None, start_date: str = None, end_date: str = None) -> pd.DataFrame:
        """
        Get sales data from SQLite database with optional filters
        """
        if not self.db_path.exists():
            logger.warning("Database doesn't exist, returning empty DataFrame")
            return pd.DataFrame()
        
        conn = sqlite3.connect(self.db_path)
        
        try:
            # Check if sales_data table exists
            cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='sales_data'")
            if cursor.fetchone() is None:
                logger.warning("sales_data table doesn't exist, returning empty DataFrame")
                return pd.DataFrame()
            
            query = "SELECT * FROM sales_data WHERE 1=1"
            params = []
            
            if vendor and vendor != "All":
                query += " AND vendor = ?"
                params.append(vendor)
            
            if start_date:
                query += " AND date >= ?"
                params.append(start_date)
            
            if end_date:
                query += " AND date <= ?"
                params.append(end_date)
            
            data = pd.read_sql_query(query, conn, params=params)
            logger.info(f"Retrieved {len(data)} sales records from database")
            return data
            
        except Exception as e:
            logger.error(f"Error retrieving sales data from database: {e}")
            return pd.DataFrame()
        finally:
            conn.close()
    
    def get_inventory_data_from_db(self, vendor: str = None) -> Dict:
        """
        Get inventory data from SQLite database with optional vendor filter
        """
        if not self.db_path.exists():
            logger.warning("Database doesn't exist, returning empty dict")
            return {}
        
        conn = sqlite3.connect(self.db_path)
        
        try:
            # Check if inventory_data table exists
            cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='inventory_data'")
            if cursor.fetchone() is None:
                logger.warning("inventory_data table doesn't exist, returning empty dict")
                return {}
            
            query = "SELECT * FROM inventory_data WHERE 1=1"
            params = []
            
            if vendor and vendor != "All":
                query += " AND vendor = ?"
                params.append(vendor)
            
            data = pd.read_sql_query(query, conn, params=params)
            
            # Convert back to dictionary format, but avoid duplicate full_name
            items = {}
            for _, row in data.iterrows():
                row_dict = row.to_dict()
                # Remove the full_name from the row_dict since it will be the key
                full_name = row_dict.pop('full_name', None)
                if full_name:
                    items[full_name] = row_dict
            
            logger.info(f"Retrieved {len(items)} inventory items from database")
            return items
            
        except Exception as e:
            logger.error(f"Error retrieving inventory data from database: {e}")
            return {}
        finally:
            conn.close()
    
    def get_database_stats(self) -> Dict:
        """
        Get database statistics
        """
        if not self.db_path.exists():
            return {
                "sales_records": 0,
                "sales_date_range": (None, None),
                "inventory_items": 0,
                "active_items": 0,
                "vendors": 0
            }
        
        conn = sqlite3.connect(self.db_path)
        
        try:
            # Check if tables exist
            cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='sales_data'")
            sales_table_exists = cursor.fetchone() is not None
            
            cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='inventory_data'")
            inventory_table_exists = cursor.fetchone() is not None
            
            # Get sales stats
            if sales_table_exists:
                sales_count = conn.execute("SELECT COUNT(*) FROM sales_data").fetchone()[0]
                # Get date range with proper handling of NULL values
                date_range_result = conn.execute("SELECT MIN(date), MAX(date) FROM sales_data WHERE date IS NOT NULL AND date != ''").fetchone()
                if date_range_result and date_range_result[0] and date_range_result[1]:
                    sales_date_range = (date_range_result[0], date_range_result[1])
                else:
                    sales_date_range = (None, None)
            else:
                sales_count = 0
                sales_date_range = (None, None)
            
            # Get inventory stats
            if inventory_table_exists:
                inventory_count = conn.execute("SELECT COUNT(*) FROM inventory_data").fetchone()[0]
                active_inventory = conn.execute("SELECT COUNT(*) FROM inventory_data WHERE is_active = 1").fetchone()[0]
                vendor_count = conn.execute("SELECT COUNT(DISTINCT vendor) FROM inventory_data").fetchone()[0]
            else:
                inventory_count = 0
                active_inventory = 0
                vendor_count = 0
            
        except Exception as e:
            logger.error(f"Error getting database stats: {e}")
            return {
                "sales_records": 0,
                "sales_date_range": (None, None),
                "inventory_items": 0,
                "active_items": 0,
                "vendors": 0
            }
        finally:
            conn.close()
        
        return {
            "sales_records": sales_count,
            "sales_date_range": sales_date_range,
            "inventory_items": inventory_count,
            "active_items": active_inventory,
            "vendors": vendor_count
        }

    def load_sales_data_by_year_incremental(self, excel_file: str, start_year: int = 2018, show_progress: bool = True) -> pd.DataFrame:
        """
        Load sales data year by year with incremental caching and progress tracking
        """
        current_year = datetime.now().year
        all_sales_data = []
        
        if show_progress:
            print(f"Loading sales data from {start_year} to {current_year}...")
            print("=" * 60)
        
        for year in range(start_year, current_year + 1):
            # Check for cached data for this specific year
            year_cache_file = self.cache_dir / f"sales_data_{year}_{Path(excel_file).name.replace('.xlsm', '').replace('.xlsx', '')}.pkl"
            
            if year_cache_file.exists():
                if show_progress:
                    print(f"📁 Loading cached data for {year}...")
                with open(year_cache_file, 'rb') as f:
                    year_data = pickle.load(f)
                if show_progress:
                    print(f"✅ {year}: {len(year_data):,} records (cached)")
            else:
                if show_progress:
                    print(f"🔄 Processing {year}...")
                
                year_data = self._load_sales_data_for_year(excel_file, year)
                
                # Cache this year's data
                with open(year_cache_file, 'wb') as f:
                    pickle.dump(year_data, f)
                
                if show_progress:
                    print(f"💾 {year}: {len(year_data):,} records (saved)")
            
            if len(year_data) > 0:
                all_sales_data.append(year_data)
        
        # Combine all years
        if all_sales_data:
            combined_data = pd.concat(all_sales_data, ignore_index=True)
            if show_progress:
                print("=" * 60)
                print(f"🎉 Total records loaded: {len(combined_data):,}")
                print(f"📊 Years with data: {len(all_sales_data)}")
        else:
            combined_data = pd.DataFrame()
            if show_progress:
                print("⚠️  No sales data found")
        
        return combined_data
    
    def _load_sales_data_for_year(self, excel_file: str, year: int) -> pd.DataFrame:
        """
        Load sales data for a specific year
        """
        year_data = []
        
        # Load SalesReceiptLine data for this year
        try:
            sr_data = pd.read_excel(excel_file, sheet_name='SalesReceiptLine')
            # Find date columns
            date_columns = [col for col in sr_data.columns if 'Date' in col or 'TxnDate' in col]
            if date_columns:
                for col in date_columns:
                    sr_data[col] = pd.to_datetime(sr_data[col], errors='coerce')
                # Filter by year
                sr_year_data = sr_data[sr_data[date_columns[0]].dt.year == year].copy()
                if len(sr_year_data) > 0:
                    sr_year_data['source'] = 'SalesReceipt'
                    sr_year_data['year'] = year
                    year_data.append(sr_year_data)
        except Exception as e:
            logger.warning(f"Error loading SalesReceipt data for {year}: {e}")
        
        # Load InvoiceLine data for this year
        try:
            inv_data = pd.read_excel(excel_file, sheet_name='InvoiceLine')
            # Find date columns
            date_columns = [col for col in inv_data.columns if 'Date' in col or 'TxnDate' in col]
            if date_columns:
                for col in date_columns:
                    inv_data[col] = pd.to_datetime(inv_data[col], errors='coerce')
                # Filter by year
                inv_year_data = inv_data[inv_data[date_columns[0]].dt.year == year].copy()
                if len(inv_year_data) > 0:
                    inv_year_data['source'] = 'Invoice'
                    inv_year_data['year'] = year
                    year_data.append(inv_year_data)
        except Exception as e:
            logger.warning(f"Error loading Invoice data for {year}: {e}")
        
        # Combine data for this year
        if year_data:
            return pd.concat(year_data, ignore_index=True)
        else:
            return pd.DataFrame()
    
    def load_vendor_sales_by_year_incremental(self, excel_file: str, vendor: str, start_year: int = 2018, show_progress: bool = True) -> pd.DataFrame:
        """
        Load vendor-specific sales data year by year with incremental caching
        """
        current_year = datetime.now().year
        all_vendor_sales = []
        
        # Load inventory data to get items for this vendor
        inv_data = pd.read_excel(excel_file, sheet_name='InventoryItem')
        vendor_items = inv_data[inv_data['PrefVendorRefFullName'] == vendor]['FullName'].tolist()
        
        if not vendor_items:
            if show_progress:
                print(f"⚠️  No items found for vendor: {vendor}")
            return pd.DataFrame()
        
        if show_progress:
            print(f"Loading sales data for vendor '{vendor}' from {start_year} to {current_year}...")
            print(f"Found {len(vendor_items)} items for this vendor")
            print("=" * 60)
        
        for year in range(start_year, current_year + 1):
            # Check for cached data for this vendor and year
            vendor_year_cache_file = self.cache_dir / f"vendor_sales_{vendor}_{year}_{Path(excel_file).name.replace('.xlsm', '').replace('.xlsx', '')}.pkl"
            
            if vendor_year_cache_file.exists():
                if show_progress:
                    print(f"📁 Loading cached data for {vendor} - {year}...")
                with open(vendor_year_cache_file, 'rb') as f:
                    year_data = pickle.load(f)
                if show_progress:
                    print(f"✅ {year}: {len(year_data):,} records (cached)")
            else:
                if show_progress:
                    print(f"🔄 Processing {vendor} - {year}...")
                
                year_data = self._load_vendor_sales_for_year(excel_file, vendor, vendor_items, year)
                
                # Cache this vendor's year data
                with open(vendor_year_cache_file, 'wb') as f:
                    pickle.dump(year_data, f)
                
                if show_progress:
                    print(f"💾 {year}: {len(year_data):,} records (saved)")
            
            if len(year_data) > 0:
                all_vendor_sales.append(year_data)
        
        # Combine all years for this vendor
        if all_vendor_sales:
            combined_data = pd.concat(all_vendor_sales, ignore_index=True)
            if show_progress:
                print("=" * 60)
                print(f"🎉 Total records for {vendor}: {len(combined_data):,}")
                print(f"📊 Years with data: {len(all_vendor_sales)}")
        else:
            combined_data = pd.DataFrame()
            if show_progress:
                print(f"⚠️  No sales data found for vendor: {vendor}")
        
        return combined_data
    
    def _load_vendor_sales_for_year(self, excel_file: str, vendor: str, vendor_items: List[str], year: int) -> pd.DataFrame:
        """
        Load vendor-specific sales data for a specific year
        """
        year_data = []
        
        # Load SalesReceiptLine data for this vendor and year
        try:
            sr_data = pd.read_excel(excel_file, sheet_name='SalesReceiptLine')
            # Filter for vendor items
            vendor_sr_data = sr_data[sr_data['SalesReceiptLineItemRefFullName'].isin(vendor_items)].copy()
            
            # Filter by year if date column exists
            date_columns = [col for col in vendor_sr_data.columns if 'Date' in col or 'TxnDate' in col]
            if date_columns and len(vendor_sr_data) > 0:
                for col in date_columns:
                    vendor_sr_data[col] = pd.to_datetime(vendor_sr_data[col], errors='coerce')
                sr_year_data = vendor_sr_data[vendor_sr_data[date_columns[0]].dt.year == year].copy()
                if len(sr_year_data) > 0:
                    sr_year_data['source'] = 'SalesReceipt'
                    sr_year_data['year'] = year
                    year_data.append(sr_year_data)
        except Exception as e:
            logger.warning(f"Error loading SalesReceipt data for {vendor} in {year}: {e}")
        
        # Load InvoiceLine data for this vendor and year
        try:
            inv_data = pd.read_excel(excel_file, sheet_name='InvoiceLine')
            # Filter for vendor items
            vendor_inv_data = inv_data[inv_data['InvoiceLineItemRefFullName'].isin(vendor_items)].copy()
            
            # Filter by year if date column exists
            date_columns = [col for col in vendor_inv_data.columns if 'Date' in col or 'TxnDate' in col]
            if date_columns and len(vendor_inv_data) > 0:
                for col in date_columns:
                    vendor_inv_data[col] = pd.to_datetime(vendor_inv_data[col], errors='coerce')
                inv_year_data = vendor_inv_data[vendor_inv_data[date_columns[0]].dt.year == year].copy()
                if len(inv_year_data) > 0:
                    inv_year_data['source'] = 'Invoice'
                    inv_year_data['year'] = year
                    year_data.append(inv_year_data)
        except Exception as e:
            logger.warning(f"Error loading Invoice data for {vendor} in {year}: {e}")
        
        # Combine data for this vendor and year
        if year_data:
            return pd.concat(year_data, ignore_index=True)
        else:
            return pd.DataFrame()

    def load_all_sales_data(self, excel_file: str) -> pd.DataFrame:
        """
        Load ALL sales data without any row limits
        """
        cache_file = self.cache_dir / f"all_sales_data_{Path(excel_file).name.replace('.xlsm', '').replace('.xlsx', '')}.pkl"
        
        # Check if cached data exists
        if cache_file.exists():
            logger.info("Loading cached ALL sales data...")
            with open(cache_file, 'rb') as f:
                cached_data = pickle.load(f)
                logger.info(f"Loaded {len(cached_data):,} sales records from cache")
                return cached_data
        
        logger.info("Loading ALL sales data from Excel (no row limits)...")
        
        # Load data without row limits
        sales_data = []
        
        # Load SalesReceiptLine without row limit
        logger.info("Loading ALL SalesReceiptLine records...")
        sr_data = pd.read_excel(excel_file, sheet_name='SalesReceiptLine')
        sr_data['source'] = 'SalesReceipt'
        logger.info(f"Loaded {len(sr_data):,} records from SalesReceiptLine")
        sales_data.append(sr_data)
        
        # Load InvoiceLine without row limit
        logger.info("Loading ALL InvoiceLine records...")
        inv_data = pd.read_excel(excel_file, sheet_name='InvoiceLine')
        inv_data['source'] = 'Invoice'
        logger.info(f"Loaded {len(inv_data):,} records from InvoiceLine")
        sales_data.append(inv_data)
        
        # Combine all chunks
        combined_data = pd.concat(sales_data, ignore_index=True)
        
        # Cache the data
        with open(cache_file, 'wb') as f:
            pickle.dump(combined_data, f)
        
        logger.info(f"Loaded and cached {len(combined_data):,} total sales records (ALL DATA)")
        return combined_data

    def load_vendor_data(self, excel_file: str) -> Dict[str, Dict]:
        """
        Load vendor data from Vendor worksheet including payment terms
        """
        cache_file = self.cache_dir / f"vendor_data_{Path(excel_file).name.replace('.xlsm', '').replace('.xlsx', '')}.pkl"
        
        # Check if cached data exists
        if cache_file.exists():
            logger.info("Loading cached vendor data...")
            with open(cache_file, 'rb') as f:
                return pickle.load(f)
        
        logger.info("Loading vendor data from Vendor worksheet...")
        
        try:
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
            
            # Cache the data
            with open(cache_file, 'wb') as f:
                pickle.dump(vendors, f)
            
            logger.info(f"Loaded and cached {len(vendors)} vendors")
            return vendors
            
        except Exception as e:
            logger.error(f"Error loading vendor data: {e}")
            return {}

if __name__ == "__main__":
    # Test the data manager
    dm = DataManager()
    excel_file = "../New folder/Gridv95.xlsm"
    
    print("🚀 Testing Incremental Data Loading System")
    print("=" * 60)
    
    # Get available vendors
    vendors = dm.get_available_vendors(excel_file)
    print(f"📋 Available vendors: {len(vendors)}")
    for vendor in vendors[:5]:  # Show first 5
        print(f"  - {vendor}")
    
    # Test incremental historical data loading (2018 to current)
    print(f"\n=== Testing Incremental Historical Data Loading ===")
    all_sales_data = dm.load_sales_data_by_year_incremental(excel_file, start_year=2018, show_progress=True)
    
    if len(all_sales_data) > 0:
        # Show data breakdown by year
        if 'year' in all_sales_data.columns:
            year_counts = all_sales_data['year'].value_counts().sort_index()
            print(f"\n📊 Sales data summary by year:")
            for year, count in year_counts.items():
                print(f"  {year}: {count:,} records")
    
    # Test vendor-specific incremental loading
    if vendors:
        test_vendor = vendors[0]
        print(f"\n=== Testing Vendor-Specific Incremental Loading ===")
        vendor_sales_data = dm.load_vendor_sales_by_year_incremental(excel_file, test_vendor, start_year=2018, show_progress=True)
        
        if len(vendor_sales_data) > 0 and 'year' in vendor_sales_data.columns:
            vendor_year_counts = vendor_sales_data['year'].value_counts().sort_index()
            print(f"\n📊 Sales data by year for {test_vendor}:")
            for year, count in vendor_year_counts.items():
                print(f"  {year}: {count:,} records")
    
    # Test inventory data loading
    print(f"\n=== Testing Inventory Data Loading ===")
    inventory_data = dm.load_inventory_data_efficient(excel_file)
    print(f"📦 Full inventory data: {len(inventory_data)} items")
    
    print(f"\n🎯 Data loading complete! All data is now cached for faster future access.") 