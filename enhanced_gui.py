#!/usr/bin/env python3
"""
Enhanced GUI with both forecasting and pricing analysis
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pandas as pd
import threading
import os
import math
import json
from typing import List, Dict
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import seaborn as sns
from pathlib import Path

from data_manager import DataManager
from forecast_engine import AdvancedForecastEngine, ForecastMethod
from pricing_analyzer import PricingAnalyzer
from advanced_analytics import AdvancedAnalytics
from real_time_dashboard import RealTimeDashboard

class EnhancedForecastGUI:
    """
    Enhanced GUI with forecasting and pricing analysis
    """
    
    def __init__(self, root):
        self.root = root
        self.root.title("Enhanced Forecasting & Pricing System")
        self.root.geometry("1400x900")
        
        # State persistence
        self.state_file = Path("app_state.json")
        self.last_loaded_file = None
        self.last_use_database = True
        self.last_incremental_update = False
        self.last_load_all_data = False
        
        # Vendor forecast caching
        self.vendor_forecast_cache = {}  # Store forecasts by vendor
        self.cache_file = Path("vendor_forecast_cache.json")
        self.current_vendor = "All"  # Track current vendor selection
        
        # Initialize components
        self.data_manager = DataManager()
        self.forecast_engine = AdvancedForecastEngine()
        self.pricing_analyzer = PricingAnalyzer()
        self.advanced_analytics = AdvancedAnalytics()
        
        # Data storage
        self.sales_data = None
        self.inventory_data = None
        self.forecast_results = []
        self.pricing_recommendations = []
        self.analytics_results = None
        self.excluded_items_forecast = set()
        self.excluded_items_po = set()
        # Persistent exclusions per vendor
        self.exclusions_file = Path("excluded_items.json")
        self.excluded_forecast_by_vendor: Dict[str, List[str]] = {}
        self.excluded_po_by_vendor: Dict[str, List[str]] = {}
        
        # Dashboard
        self.dashboard = None
        
        # Configure style
        self.setup_styles()
        
        # Create GUI
        self.create_widgets()
        
        # Load last state and cache
        self.load_last_state()
        self.load_vendor_cache()
        self.load_exclusions()
        # Initialize exclusion sets for default vendor selections
        try:
            default_vendor = getattr(self, 'vendor_var', tk.StringVar(value="All")).get() if hasattr(self, 'vendor_var') else "All"
            self.excluded_items_forecast = set(self.excluded_forecast_by_vendor.get(default_vendor, self.excluded_forecast_by_vendor.get("All", [])))
        except Exception:
            self.excluded_items_forecast = set(self.excluded_forecast_by_vendor.get("All", []))
        try:
            default_po_vendor = getattr(self, 'po_vendor_var', tk.StringVar(value="All")).get() if hasattr(self, 'po_vendor_var') else "All"
            self.excluded_items_po = set(self.excluded_po_by_vendor.get(default_po_vendor, self.excluded_po_by_vendor.get("All", [])))
        except Exception:
            self.excluded_items_po = set(self.excluded_po_by_vendor.get("All", []))
        
        # Set up window close handler
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
    def save_state(self):
        """Save current application state"""
        try:
            state = {
                'last_file': self.last_loaded_file,
                'use_database': self.last_use_database,
                'incremental_update': self.last_incremental_update,
                'load_all_data': self.last_load_all_data,
                'data_loaded': self.sales_data is not None and self.inventory_data is not None
            }
            
            with open(self.state_file, 'w') as f:
                json.dump(state, f, indent=2)
                
        except Exception as e:
            print(f"Error saving state: {e}")
    
    def load_last_state(self):
        """Load last application state"""
        try:
            if self.state_file.exists():
                with open(self.state_file, 'r') as f:
                    state = json.load(f)
                
                self.last_loaded_file = state.get('last_file')
                self.last_use_database = state.get('use_database', True)
                self.last_incremental_update = state.get('incremental_update', False)
                self.last_load_all_data = state.get('load_all_data', False)
                
                # Update GUI elements with last state
                if hasattr(self, 'file_var') and self.last_loaded_file:
                    self.file_var.set(self.last_loaded_file)
                
                if hasattr(self, 'use_database_var'):
                    self.use_database_var.set(self.last_use_database)
                
                if hasattr(self, 'incremental_update_var'):
                    self.incremental_update_var.set(self.last_incremental_update)
                
                if hasattr(self, 'load_all_data_var'):
                    self.load_all_data_var.set(self.last_load_all_data)
                
                # Auto-load data if we have a valid file and data was previously loaded
                if (self.last_loaded_file and 
                    os.path.exists(self.last_loaded_file) and 
                    state.get('data_loaded', False)):
                    
                    # Schedule auto-load after GUI is fully initialized
                    self.root.after(1000, self.auto_load_last_data)
                    
        except Exception as e:
            print(f"Error loading state: {e}")
    
    def auto_load_last_data(self):
        """Automatically load the last used data"""
        if self.last_loaded_file and os.path.exists(self.last_loaded_file):
            self.auto_load_status_var.set("Auto-loading last data...")
            self.load_data()
    
    def reload_last_data(self):
        """Manually reload the last used data"""
        if self.last_loaded_file and os.path.exists(self.last_loaded_file):
            self.auto_load_status_var.set("Reloading last data...")
            self.load_data()
        else:
            messagebox.showwarning("No Last Data", "No previous data file found or file no longer exists.")
    
    def on_closing(self):
        """Handle application shutdown"""
        try:
            # Save current state before closing
            self.save_state()
            print("Application state saved successfully")
        except Exception as e:
            print(f"Error saving state on close: {e}")
        
        # Close the application
        self.root.destroy()
        
    def setup_styles(self):
        """Configure modern styling"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure colors
        style.configure('Title.TLabel', font=('Arial', 16, 'bold'))
        style.configure('Header.TLabel', font=('Arial', 12, 'bold'))
        style.configure('Success.TLabel', foreground='green')
        style.configure('Error.TLabel', foreground='red')
        style.configure('Warning.TLabel', foreground='orange')
        # Thicker, centered treeview headers
        style.configure('Treeview.Heading', padding=(8, 10), anchor='center')
        
    def create_widgets(self):
        """Create the main GUI layout"""
        
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="Enhanced Forecasting & Pricing System", 
                               style='Title.TLabel')
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Data Management Tab
        self.create_data_tab()
        
        # Forecasting Tab
        self.create_forecast_tab()
        
        # Purchase Orders Tab (for vendor-specific forecasts)
        self.create_purchase_orders_tab()
        
        # Pricing Analysis Tab
        self.create_pricing_tab()
        
        # Analytics Tab
        self.create_analytics_tab()
        
        # Dashboard Tab
        self.create_dashboard_tab()
        
    def create_data_tab(self):
        """Create data loading tab"""
        data_frame = ttk.Frame(self.notebook)
        self.notebook.add(data_frame, text="Data")
        
        # File selection
        file_frame = ttk.LabelFrame(data_frame, text="File Selection", padding="10")
        file_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), padx=10, pady=5)
        
        ttk.Label(file_frame, text="Excel File:").grid(row=0, column=0, sticky=tk.W)
        self.file_var = tk.StringVar()
        file_entry = ttk.Entry(file_frame, textvariable=self.file_var, width=50)
        file_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(5, 5))
        
        browse_btn = ttk.Button(file_frame, text="Browse", command=self.browse_file)
        browse_btn.grid(row=0, column=2, padx=(0, 5))
        
        load_btn = ttk.Button(file_frame, text="Load Data", command=self.load_data)
        load_btn.grid(row=0, column=3, padx=(0, 5))
        
        # Force refresh button
        force_refresh_btn = ttk.Button(file_frame, text="Force Refresh", command=self.force_refresh_data)
        force_refresh_btn.grid(row=0, column=4, padx=(0, 5))
        
        file_frame.columnconfigure(1, weight=1)
        
        # Options frame
        options_frame = ttk.LabelFrame(data_frame, text="Loading Options", padding="10")
        options_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), padx=10, pady=5)
        
        # Database options
        self.use_database_var = tk.BooleanVar(value=True)
        db_check = ttk.Checkbutton(options_frame, text="Use Database (faster)", variable=self.use_database_var)
        db_check.grid(row=0, column=0, sticky=tk.W, padx=(0, 20))
        
        self.incremental_update_var = tk.BooleanVar(value=True)
        incremental_check = ttk.Checkbutton(options_frame, text="Incremental Update", variable=self.incremental_update_var)
        incremental_check.grid(row=0, column=1, sticky=tk.W, padx=(0, 20))
        
        self.load_all_data_var = tk.BooleanVar(value=False)
        all_data_check = ttk.Checkbutton(options_frame, text="Load All Data (slower)", variable=self.load_all_data_var)
        all_data_check.grid(row=0, column=2, sticky=tk.W)
        
        # Status frame
        status_frame = ttk.LabelFrame(data_frame, text="Status", padding="10")
        status_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), padx=10, pady=5)
        
        self.data_status_var = tk.StringVar(value="No data loaded")
        status_label = ttk.Label(status_frame, textvariable=self.data_status_var)
        status_label.grid(row=0, column=0, sticky=tk.W)
        
        self.db_stats_var = tk.StringVar(value="")
        db_stats_label = ttk.Label(status_frame, textvariable=self.db_stats_var)
        db_stats_label.grid(row=1, column=0, sticky=tk.W, pady=(5, 0))
        
        self.auto_load_status_var = tk.StringVar(value="")
        auto_load_label = ttk.Label(status_frame, textvariable=self.auto_load_status_var, foreground="blue")
        auto_load_label.grid(row=2, column=0, sticky=tk.W, pady=(5, 0))
        
        # Progress frame
        progress_frame = ttk.LabelFrame(data_frame, text="Progress", padding="10")
        progress_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), padx=10, pady=5)
        
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 5))
        
        self.progress_label = ttk.Label(progress_frame, text="Ready")
        self.progress_label.grid(row=1, column=0, sticky=tk.W)
        
        progress_frame.columnconfigure(0, weight=1)
        
        # Configure grid weights
        data_frame.columnconfigure(0, weight=1)
        data_frame.rowconfigure(2, weight=1)
    
    def create_forecast_tab(self):
        """Create forecasting tab"""
        forecast_frame = ttk.Frame(self.notebook)
        self.notebook.add(forecast_frame, text="Forecasting")
        
        # Parameters
        params_frame = ttk.LabelFrame(forecast_frame, text="Forecast Parameters", padding="10")
        params_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Forecast period
        ttk.Label(params_frame, text="Forecast Period (days):").grid(row=0, column=0, sticky=tk.W)
        self.period_var = tk.StringVar(value="60")
        period_entry = ttk.Entry(params_frame, textvariable=self.period_var, width=10)
        period_entry.grid(row=0, column=1, sticky=tk.W, padx=(5, 20))
        
        # Vendor filter
        ttk.Label(params_frame, text="Vendor Filter:").grid(row=0, column=2, sticky=tk.W)
        self.vendor_var = tk.StringVar(value="All")
        self.vendor_combo = ttk.Combobox(params_frame, textvariable=self.vendor_var, 
                                        values=["All"], state="readonly", width=20)
        self.vendor_combo.grid(row=0, column=3, sticky=tk.W, padx=(5, 20))
        self.vendor_combo.bind('<<ComboboxSelected>>', self.on_vendor_selection_change)
        
        # Forecast method
        ttk.Label(params_frame, text="Forecast Method:").grid(row=0, column=4, sticky=tk.W)
        self.method_var = tk.StringVar(value="weighted_average")
        method_combo = ttk.Combobox(params_frame, textvariable=self.method_var, 
                                    values=["weighted_average", "exponential_smoothing", "linear", 
                                           "moving_average", "seasonal", "random_forest", "exponential", "all"], 
                                    state="readonly", width=15)
        method_combo.grid(row=0, column=5, sticky=tk.W, padx=(5, 0))
        
        # Active items only checkbox
        self.active_items_only_var = tk.BooleanVar(value=True)
        active_items_check = ttk.Checkbutton(params_frame, text="Active Items Only", 
                                           variable=self.active_items_only_var)
        active_items_check.grid(row=1, column=0, columnspan=2, sticky=tk.W, pady=(5, 0))
        
        # Generate buttons
        forecast_btn = ttk.Button(forecast_frame, text="Generate Forecast", command=self.generate_forecast)
        forecast_btn.grid(row=2, column=0, pady=(10, 0))
        
        all_items_btn = ttk.Button(forecast_frame, text="Generate Forecast for All Items", command=self.generate_forecast_all_items)
        all_items_btn.grid(row=1, column=1, pady=(10, 0), padx=(10, 0))
        
        # Progress tracking
        progress_frame = ttk.Frame(forecast_frame)
        progress_frame.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=(10, 0))
        
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 10))
        
        self.progress_label = ttk.Label(progress_frame, text="Ready to generate forecast")
        self.progress_label.grid(row=0, column=1, sticky=tk.W)
        
        # Results
        results_frame = ttk.LabelFrame(forecast_frame, text="Forecast Results", padding="10")
        results_frame.grid(row=3, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(10, 0))
        # Allow treeview to expand and scrollbars to layout
        results_frame.columnconfigure(0, weight=1)
        results_frame.rowconfigure(0, weight=1)
        
        # Results treeview - match VBA ItemDetail format exactly with ABC and additional metrics
        columns = ('Exclude', 'Item Number', 'Description', 'Vendor', 'ABC', 'Purchase Price', 'On Hand', 'On Order', 
                  'Avg Daily Sales', 'Days On Hand', 'Days Until Stockout', 'Reorder Point', 'Min Level', 'Max Level', 'Min Lot', 'Round To',
                  'Expected Sales', 'Suggested Qty', 'Actual Qty', 'Override Qty', 'Total Purchase Price')
        self.forecast_tree = ttk.Treeview(results_frame, columns=columns, show='headings', height=10)
        self.forecast_sort_column = None
        self.forecast_sort_reverse = False
        
        # Set column widths to match VBA exactly with ABC and additional metrics
        column_widths = {
            'Exclude': 80,
            'Item Number': 100,
            'Description': 150,
            'Vendor': 120,
            'ABC': 50,
            'Purchase Price': 100,
            'On Hand': 80,
            'On Order': 80,
            'Avg Daily Sales': 100,
            'Days On Hand': 100,
            'Days Until Stockout': 120,
            'Reorder Point': 100,
            'Min Level': 100,
            'Max Level': 100,
            'Min Lot': 80,
            'Round To': 80,
            'Expected Sales': 100,
            'Suggested Qty': 100,
            'Actual Qty': 100,
            'Override Qty': 100,
            'Total Purchase Price': 120
        }
        
        for col in columns:
            if col == 'Exclude':
                self.forecast_tree.heading(col, text=col)
            else:
                self.forecast_tree.heading(col, text=col, command=lambda c=col: self.sort_forecast_tree(c))
            # Center most columns for readability, keep description left-aligned
            anchor = tk.CENTER if col != 'Description' else tk.W
            self.forecast_tree.column(col, width=column_widths[col], anchor=anchor, stretch=False)
        
        scrollbar = ttk.Scrollbar(results_frame, orient=tk.VERTICAL, command=self.forecast_tree.yview)
        h_scrollbar = ttk.Scrollbar(results_frame, orient=tk.HORIZONTAL, command=self.forecast_tree.xview)
        self.forecast_tree.configure(yscrollcommand=scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Configure color tags for the treeview
        self.forecast_tree.tag_configure('red', background='#ffcccc')
        self.forecast_tree.tag_configure('yellow', background='#ffffcc')
        self.forecast_tree.tag_configure('green', background='#ccffcc')
        self.forecast_tree.tag_configure('normal', background='white')
        
        self.forecast_tree.grid(row=0, column=0, sticky=(tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        h_scrollbar.grid(row=1, column=0, sticky=(tk.W, tk.E), columnspan=2)
        self.forecast_tree.bind('<Button-1>', self.on_forecast_tree_click)
        
        # Summary metrics frame
        summary_frame = ttk.LabelFrame(forecast_frame, text="Forecast Summary", padding="10")
        summary_frame.grid(row=4, column=0, sticky=(tk.W, tk.E), pady=(10, 0))
        
        # Summary metrics
        self.summary_vars = {
            'total_items': tk.StringVar(value="Total Items: 0"),
            'abc_distribution': tk.StringVar(value="ABC Distribution: A:0, B:0, C:0"),
            'total_cost': tk.StringVar(value="Total Estimated Purchase Cost: $0.00"),
            'avg_confidence': tk.StringVar(value="Average Confidence: 0%"),
            'high_priority': tk.StringVar(value="High Priority Items (A Class): 0")
        }
        
        # Create summary labels
        for i, (key, var) in enumerate(self.summary_vars.items()):
            label = ttk.Label(summary_frame, textvariable=var, style='Info.TLabel')
            label.grid(row=i//2, column=i%2, sticky=tk.W, padx=(0, 20))
        
        # Export button
        export_btn = ttk.Button(forecast_frame, text="Export Forecast", command=self.export_forecast)
        export_btn.grid(row=5, column=0, pady=(10, 0))
        
        # Cache management button
        cache_btn = ttk.Button(forecast_frame, text="Clear Forecast Cache", command=self.clear_vendor_cache)
        cache_btn.grid(row=5, column=1, pady=(10, 0), padx=(10, 0))
        
    def create_purchase_orders_tab(self):
        """Create purchase orders tab for vendor-specific forecasts"""
        po_frame = ttk.Frame(self.notebook)
        self.notebook.add(po_frame, text="Purchase Orders")
        
        # Parameters
        params_frame = ttk.LabelFrame(po_frame, text="Purchase Order Parameters", padding="10")
        params_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Forecast period
        ttk.Label(params_frame, text="Forecast Period (days):").grid(row=0, column=0, sticky=tk.W)
        self.po_period_var = tk.StringVar(value="60")
        po_period_entry = ttk.Entry(params_frame, textvariable=self.po_period_var, width=10)
        po_period_entry.grid(row=0, column=1, sticky=tk.W, padx=(5, 20))
        
        # Vendor filter (required for purchase orders)
        ttk.Label(params_frame, text="Vendor:").grid(row=0, column=2, sticky=tk.W)
        self.po_vendor_var = tk.StringVar(value="All")
        self.po_vendor_combo = ttk.Combobox(params_frame, textvariable=self.po_vendor_var, 
                                           values=["All"], state="readonly", width=20)
        self.po_vendor_combo.grid(row=0, column=3, sticky=tk.W, padx=(5, 20))
        self.po_vendor_combo.bind('<<ComboboxSelected>>', self.on_po_vendor_selection_change)
        
        # Forecast method
        ttk.Label(params_frame, text="Forecast Method:").grid(row=0, column=4, sticky=tk.W)
        self.po_method_var = tk.StringVar(value="weighted_average")
        po_method_combo = ttk.Combobox(params_frame, textvariable=self.po_method_var, 
                                      values=["weighted_average", "exponential_smoothing", "linear", 
                                             "moving_average", "seasonal", "random_forest", "exponential", "all"], 
                                      state="readonly", width=15)
        po_method_combo.grid(row=0, column=5, sticky=tk.W, padx=(5, 0))
        
        # Generate button (vendor-specific only)
        po_forecast_btn = ttk.Button(po_frame, text="Generate Vendor Forecast", command=self.generate_po_forecast)
        po_forecast_btn.grid(row=1, column=0, pady=(10, 0))
        
        # Progress tracking
        po_progress_frame = ttk.Frame(po_frame)
        po_progress_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(10, 0))
        
        self.po_progress_var = tk.DoubleVar()
        self.po_progress_bar = ttk.Progressbar(po_progress_frame, variable=self.po_progress_var, maximum=100)
        self.po_progress_bar.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 10))
        
        self.po_progress_label = ttk.Label(po_progress_frame, text="Ready to generate vendor forecast")
        self.po_progress_label.grid(row=0, column=1, sticky=tk.W)
        
        # Results
        po_results_frame = ttk.LabelFrame(po_frame, text="Purchase Order Results", padding="10")
        po_results_frame.grid(row=3, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(10, 0))
        po_results_frame.columnconfigure(0, weight=1)
        po_results_frame.rowconfigure(0, weight=1)
        
        # Results treeview - same format as forecasting tab
        columns = ('Exclude', 'Item Number', 'Description', 'ABC', 'Purchase Price', 'On Hand', 'On Order', 
                  'Avg Daily Sales', 'Days On Hand', 'Days Until Stockout', 'Reorder Point', 'Min Level', 'Max Level', 'Min Lot', 'Round To',
                  'Expected Sales', 'Suggested Qty', 'Actual Qty', 'Override Qty', 'Total Purchase Price')
        self.po_forecast_tree = ttk.Treeview(po_results_frame, columns=columns, show='headings', height=10)
        self.po_forecast_sort_column = None
        self.po_forecast_sort_reverse = False
        
        # Set column widths to match VBA exactly with ABC and additional metrics
        column_widths = {
            'Exclude': 80,
            'Item Number': 100,
            'Description': 150,
            'ABC': 50,
            'Purchase Price': 100,
            'On Hand': 80,
            'On Order': 80,
            'Avg Daily Sales': 100,
            'Days On Hand': 100,
            'Days Until Stockout': 120,
            'Reorder Point': 100,
            'Min Level': 100,
            'Max Level': 100,
            'Min Lot': 80,
            'Round To': 80,
            'Expected Sales': 100,
            'Suggested Qty': 100,
            'Actual Qty': 100,
            'Override Qty': 100,
            'Total Purchase Price': 120
        }
        
        for col in columns:
            if col == 'Exclude':
                self.po_forecast_tree.heading(col, text=col)
            else:
                self.po_forecast_tree.heading(col, text=col, command=lambda c=col: self.sort_po_forecast_tree(c))
            anchor = tk.CENTER if col != 'Description' else tk.W
            self.po_forecast_tree.column(col, width=column_widths[col], anchor=anchor, stretch=False)
        
        po_scrollbar = ttk.Scrollbar(po_results_frame, orient=tk.VERTICAL, command=self.po_forecast_tree.yview)
        po_h_scrollbar = ttk.Scrollbar(po_results_frame, orient=tk.HORIZONTAL, command=self.po_forecast_tree.xview)
        self.po_forecast_tree.configure(yscrollcommand=po_scrollbar.set, xscrollcommand=po_h_scrollbar.set)
        self.po_forecast_tree.bind('<Button-1>', self.on_po_tree_click)
        
        # Configure color tags for the treeview
        self.po_forecast_tree.tag_configure('red', background='#ffcccc')
        self.po_forecast_tree.tag_configure('yellow', background='#ffffcc')
        self.po_forecast_tree.tag_configure('green', background='#ccffcc')
        self.po_forecast_tree.tag_configure('normal', background='white')
        
        self.po_forecast_tree.grid(row=0, column=0, sticky=(tk.N, tk.S))
        po_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        po_h_scrollbar.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
        # Vendor Information frame (including payment terms)
        po_vendor_info_frame = ttk.LabelFrame(po_frame, text="Vendor Information", padding="10")
        po_vendor_info_frame.grid(row=4, column=0, sticky=(tk.W, tk.E), pady=(10, 0))
        
        # Vendor details labels
        self.po_vendor_name_label = ttk.Label(po_vendor_info_frame, text="Vendor: Not Selected")
        self.po_vendor_name_label.grid(row=0, column=0, sticky=tk.W, padx=(0, 20))
        
        self.po_vendor_terms_label = ttk.Label(po_vendor_info_frame, text="Payment Terms: -")
        self.po_vendor_terms_label.grid(row=0, column=1, sticky=tk.W, padx=(0, 20))
        
        self.po_vendor_company_label = ttk.Label(po_vendor_info_frame, text="Company: -")
        self.po_vendor_company_label.grid(row=0, column=2, sticky=tk.W, padx=(0, 20))
        
        # Summary metrics frame
        po_summary_frame = ttk.LabelFrame(po_frame, text="Purchase Order Summary", padding="10")
        po_summary_frame.grid(row=5, column=0, sticky=(tk.W, tk.E), pady=(10, 0))
        
        # Summary metrics
        self.po_summary_vars = {
            'total_items': tk.StringVar(value="Total Items: 0"),
            'abc_distribution': tk.StringVar(value="ABC Distribution: A:0, B:0, C:0"),
            'total_cost': tk.StringVar(value="Total Estimated Purchase Cost: $0.00"),
            'avg_confidence': tk.StringVar(value="Average Confidence: 0%"),
            'high_priority': tk.StringVar(value="High Priority Items (A Class): 0")
        }
        
        # Create summary labels
        for i, (key, var) in enumerate(self.po_summary_vars.items()):
            label = ttk.Label(po_summary_frame, textvariable=var, style='Info.TLabel')
            label.grid(row=i//2, column=i%2, sticky=tk.W, padx=(0, 20))
        
        # Export button
        po_export_btn = ttk.Button(po_frame, text="Export Purchase Order", command=self.export_po_forecast)
        po_export_btn.grid(row=5, column=0, pady=(10, 0))
        
        # Cache management button
        po_cache_btn = ttk.Button(po_frame, text="Clear PO Cache", command=self.clear_po_vendor_cache)
        po_cache_btn.grid(row=5, column=1, pady=(10, 0), padx=(10, 0))
        
        # Configure grid weights for the frame
        po_frame.columnconfigure(0, weight=1)
        po_frame.rowconfigure(3, weight=1)
        po_results_frame.columnconfigure(0, weight=1)
        po_results_frame.rowconfigure(0, weight=1)
    
    def create_pricing_tab(self):
        """Create pricing analysis tab"""
        pricing_frame = ttk.Frame(self.notebook)
        self.notebook.add(pricing_frame, text="Pricing Analysis")
        
        # Pricing parameters
        params_frame = ttk.LabelFrame(pricing_frame, text="Pricing Parameters", padding="10")
        params_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # ABC class filter
        ttk.Label(params_frame, text="ABC Class Filter:").grid(row=0, column=0, sticky=tk.W)
        self.abc_filter_var = tk.StringVar(value="All")
        abc_combo = ttk.Combobox(params_frame, textvariable=self.abc_filter_var, 
                                 values=["All", "A", "B", "C"], state="readonly", width=10)
        abc_combo.grid(row=0, column=1, sticky=tk.W, padx=(5, 20))
        
        # Confidence threshold
        ttk.Label(params_frame, text="Min Confidence (%):").grid(row=0, column=2, sticky=tk.W)
        self.confidence_var = tk.StringVar(value="70")
        confidence_entry = ttk.Entry(params_frame, textvariable=self.confidence_var, width=10)
        confidence_entry.grid(row=0, column=3, sticky=tk.W, padx=(5, 0))
        
        # Generate pricing analysis button
        pricing_btn = ttk.Button(pricing_frame, text="Generate Pricing Analysis", command=self.generate_pricing_analysis)
        pricing_btn.grid(row=1, column=0, pady=(10, 0))
        
        # Pricing results
        results_frame = ttk.LabelFrame(pricing_frame, text="Pricing Recommendations", padding="10")
        results_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(10, 0))
        
        # Results treeview with additional purchasing metrics
        columns = ('Item', 'ABC', 'Current Price', 'Cost', 'Recommended', 'Change %', 'Margin %', 
                  'Sales Volume', 'Revenue', 'Confidence', 'Reasoning')
        self.pricing_tree = ttk.Treeview(results_frame, columns=columns, show='headings', height=10)
        
        # Set column widths for better readability
        column_widths = {
            'Item': 150,
            'ABC': 50,
            'Current Price': 100,
            'Cost': 80,
            'Recommended': 100,
            'Change %': 80,
            'Margin %': 80,
            'Sales Volume': 100,
            'Revenue': 100,
            'Confidence': 80,
            'Reasoning': 200
        }
        
        for col in columns:
            self.pricing_tree.heading(col, text=col)
            self.pricing_tree.column(col, width=column_widths.get(col, 100))
        
        scrollbar = ttk.Scrollbar(results_frame, orient=tk.VERTICAL, command=self.pricing_tree.yview)
        self.pricing_tree.configure(yscrollcommand=scrollbar.set)
        
        self.pricing_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Export button
        export_btn = ttk.Button(pricing_frame, text="Export Pricing Report", command=self.export_pricing)
        export_btn.grid(row=3, column=0, pady=(10, 0))
        
    def create_analytics_tab(self):
        """Create advanced analytics tab"""
        analytics_frame = ttk.Frame(self.notebook)
        self.notebook.add(analytics_frame, text="Advanced Analytics")
        
        # Create main frame with scrollbar
        main_frame = ttk.Frame(analytics_frame)
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        analytics_frame.columnconfigure(0, weight=1)
        analytics_frame.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        
        # Create canvas and scrollbar
        canvas = tk.Canvas(main_frame)
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Control buttons frame
        control_frame = ttk.LabelFrame(scrollable_frame, text="Analytics Controls", padding="10")
        control_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Generate analytics button
        self.generate_analytics_btn = ttk.Button(
            control_frame, 
            text="Generate Advanced Analytics", 
            command=self.generate_advanced_analytics
        )
        self.generate_analytics_btn.grid(row=0, column=0, padx=(0, 10))
        
        # Export analytics button
        self.export_analytics_btn = ttk.Button(
            control_frame, 
            text="Export Analytics Report", 
            command=self.export_analytics_report,
            state="disabled"
        )
        self.export_analytics_btn.grid(row=0, column=1, padx=(0, 10))
        
        # Analytics status
        self.analytics_status_var = tk.StringVar(value="Ready to generate analytics")
        analytics_status_label = ttk.Label(control_frame, textvariable=self.analytics_status_var)
        analytics_status_label.grid(row=0, column=2, padx=(10, 0))
        
        # Summary frame
        summary_frame = ttk.LabelFrame(scrollable_frame, text="Analytics Summary", padding="10")
        summary_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Summary text widget
        self.summary_text = tk.Text(summary_frame, height=8, width=80)
        summary_scrollbar = ttk.Scrollbar(summary_frame, orient="vertical", command=self.summary_text.yview)
        self.summary_text.configure(yscrollcommand=summary_scrollbar.set)
        
        self.summary_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        summary_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        summary_frame.columnconfigure(0, weight=1)
        summary_frame.rowconfigure(0, weight=1)
        
        # Results frames
        self.create_turnover_frame(scrollable_frame)
        self.create_carrying_costs_frame(scrollable_frame)
        self.create_supplier_performance_frame(scrollable_frame)
        self.create_demand_variability_frame(scrollable_frame)
        
        # Create charts notebook with separate tabs
        charts_notebook = ttk.Notebook(scrollable_frame)
        charts_notebook.grid(row=6, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Create individual chart tabs
        self.create_turnover_chart_tab(charts_notebook)
        self.create_carrying_costs_chart_tab(charts_notebook)
        self.create_supplier_performance_chart_tab(charts_notebook)
        self.create_demand_variability_chart_tab(charts_notebook)
        
        # Configure canvas and scrollbar
        canvas.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Configure main frame weights
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(0, weight=1)
    
    def create_turnover_frame(self, parent):
        """Create inventory turnover results frame"""
        frame = ttk.LabelFrame(parent, text="Inventory Turnover Analysis", padding="10")
        frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Create Treeview for turnover results
        columns = ('Item', 'Turnover Rate', 'Days Inventory', 'Qty on Hand', 'Performance', 'ABC Class')
        self.turnover_tree = ttk.Treeview(frame, columns=columns, show='headings', height=6)
        
        # Configure columns with sorting
        for col in columns:
            self.turnover_tree.heading(col, text=col, command=lambda c=col: self.sort_analytics_tree(self.turnover_tree, c))
            self.turnover_tree.column(col, width=120)
        
        # Add scrollbar
        turnover_scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.turnover_tree.yview)
        self.turnover_tree.configure(yscrollcommand=turnover_scrollbar.set)
        
        self.turnover_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        turnover_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)
    
    def create_carrying_costs_frame(self, parent):
        """Create carrying costs results frame"""
        frame = ttk.LabelFrame(parent, text="Carrying Costs Analysis", padding="10")
        frame.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Create Treeview for carrying costs results
        columns = ('Item', 'Avg Inventory Value', 'Annual Cost', 'Cost %', 'Qty on Hand', 'Risk Level')
        self.carrying_costs_tree = ttk.Treeview(frame, columns=columns, show='headings', height=6)
        
        # Configure columns with sorting
        for col in columns:
            self.carrying_costs_tree.heading(col, text=col, command=lambda c=col: self.sort_analytics_tree(self.carrying_costs_tree, c))
            self.carrying_costs_tree.column(col, width=140)
        
        # Add scrollbar
        carrying_scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.carrying_costs_tree.yview)
        self.carrying_costs_tree.configure(yscrollcommand=carrying_scrollbar.set)
        
        self.carrying_costs_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        carrying_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)
    
    def create_supplier_performance_frame(self, parent):
        """Create supplier performance results frame"""
        frame = ttk.LabelFrame(parent, text="Supplier Performance Analysis", padding="10")
        frame.grid(row=4, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Create Treeview for supplier performance results
        columns = ('Supplier', 'Items', 'Performance Score', 'Risk Level', 'Total Spend')
        self.supplier_tree = ttk.Treeview(frame, columns=columns, show='headings', height=6)
        
        # Configure columns with sorting
        for col in columns:
            self.supplier_tree.heading(col, text=col, command=lambda c=col: self.sort_analytics_tree(self.supplier_tree, c))
            self.supplier_tree.column(col, width=140)
        
        # Add scrollbar
        supplier_scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.supplier_tree.yview)
        self.supplier_tree.configure(yscrollcommand=supplier_scrollbar.set)
        
        self.supplier_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        supplier_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)
    
    def create_demand_variability_frame(self, parent):
        """Create demand variability results frame"""
        frame = ttk.LabelFrame(parent, text="Demand Variability Analysis", padding="10")
        frame.grid(row=5, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Create Treeview for demand variability results
        columns = ('Item', 'Variability Rating', 'CV', 'Seasonality', 'Trend Strength')
        self.demand_variability_tree = ttk.Treeview(frame, columns=columns, show='headings', height=6)
        
        # Configure columns with sorting
        for col in columns:
            self.demand_variability_tree.heading(col, text=col, command=lambda c=col: self.sort_analytics_tree(self.demand_variability_tree, c))
            self.demand_variability_tree.column(col, width=140)
        
        # Add scrollbar
        demand_scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.demand_variability_tree.yview)
        self.demand_variability_tree.configure(yscrollcommand=demand_scrollbar.set)
        
        self.demand_variability_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        demand_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)
    
    def create_turnover_chart_tab(self, parent):
        """Create turnover performance chart tab"""
        frame = ttk.Frame(parent)
        parent.add(frame, text="Turnover Performance")
        
        # Create matplotlib figure
        self.turnover_fig, self.turnover_ax = plt.subplots(figsize=(10, 6))
        self.turnover_canvas = FigureCanvasTkAgg(self.turnover_fig, frame)
        self.turnover_canvas.get_tk_widget().grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Update button
        update_btn = ttk.Button(frame, text="Update Turnover Chart", command=self.update_turnover_chart)
        update_btn.grid(row=1, column=0, pady=(10, 0))
        
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)
    
    def create_carrying_costs_chart_tab(self, parent):
        """Create carrying costs chart tab"""
        frame = ttk.Frame(parent)
        parent.add(frame, text="Carrying Costs")
        
        # Create matplotlib figure
        self.carrying_fig, self.carrying_ax = plt.subplots(figsize=(10, 6))
        self.carrying_canvas = FigureCanvasTkAgg(self.carrying_fig, frame)
        self.carrying_canvas.get_tk_widget().grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Update button
        update_btn = ttk.Button(frame, text="Update Carrying Costs Chart", command=self.update_carrying_costs_chart)
        update_btn.grid(row=1, column=0, pady=(10, 0))
        
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)
    
    def create_supplier_performance_chart_tab(self, parent):
        """Create supplier performance chart tab"""
        frame = ttk.Frame(parent)
        parent.add(frame, text="Supplier Performance")
        
        # Vendor selection for supplier performance
        vendor_frame = ttk.Frame(frame)
        vendor_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Label(vendor_frame, text="Select Vendor:").grid(row=0, column=0, sticky=tk.W)
        self.supplier_vendor_var = tk.StringVar(value="All")
        self.supplier_vendor_combo = ttk.Combobox(vendor_frame, textvariable=self.supplier_vendor_var, 
                                                 values=["All"], state="readonly", width=20)
        self.supplier_vendor_combo.grid(row=0, column=1, sticky=tk.W, padx=(5, 10))
        
        # Update button
        update_btn = ttk.Button(vendor_frame, text="Update Chart", command=self.update_supplier_performance_chart)
        update_btn.grid(row=0, column=2, padx=(10, 0))
        
        # Create matplotlib figure
        self.supplier_fig, self.supplier_ax = plt.subplots(figsize=(10, 6))
        self.supplier_canvas = FigureCanvasTkAgg(self.supplier_fig, frame)
        self.supplier_canvas.get_tk_widget().grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(1, weight=1)
        
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)
    
    def create_demand_variability_chart_tab(self, parent):
        """Create demand variability chart tab"""
        frame = ttk.Frame(parent)
        parent.add(frame, text="Demand Variability")
        
        # Create matplotlib figure
        self.demand_fig, self.demand_ax = plt.subplots(figsize=(10, 6))
        self.demand_canvas = FigureCanvasTkAgg(self.demand_fig, frame)
        self.demand_canvas.get_tk_widget().grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Update button
        update_btn = ttk.Button(frame, text="Update Demand Variability Chart", command=self.update_demand_variability_chart)
        update_btn.grid(row=1, column=0, pady=(10, 0))
        
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)
    
    def create_dashboard_tab(self):
        """Create real-time dashboard tab"""
        dashboard_frame = ttk.Frame(self.notebook)
        self.notebook.add(dashboard_frame, text="Real-Time Dashboard")
        
        # Initialize dashboard when data is loaded
        if self.sales_data is not None and self.inventory_data is not None:
            self.dashboard = RealTimeDashboard(
                dashboard_frame, 
                self.data_manager, 
                self.forecast_engine, 
                self.pricing_analyzer
            )
            self.dashboard.update_data(self.sales_data, self.inventory_data)
        else:
            # Show placeholder
            placeholder_frame = ttk.Frame(dashboard_frame)
            placeholder_frame.pack(expand=True, fill=tk.BOTH)
            
            ttk.Label(placeholder_frame, 
                     text="Load data first to view the real-time dashboard", 
                     font=("Arial", 14)).pack(expand=True)
            
            ttk.Button(placeholder_frame, 
                      text="Load Data", 
                      command=self.load_data).pack(pady=20)
        
    def browse_file(self):
        """Browse for Excel file"""
        filename = filedialog.askopenfilename(
            title="Select Excel File",
            filetypes=[("Excel files", "*.xlsx *.xlsm"), ("All files", "*.*")]
        )
        if filename:
            self.file_var.set(filename)
            
    def load_data(self):
        """Load data from Excel file"""
        def load_data_thread():
            try:
                self.data_status_var.set("Loading data...")
                self.root.update()
                
                filename = self.file_var.get()
                if not filename or not os.path.exists(filename):
                    messagebox.showerror("Error", "Please select a valid Excel file")
                    return
                
                # Load data using data manager
                if self.use_database_var.get():
                    # Use database as primary source
                    if self.incremental_update_var.get():
                        # Perform incremental update
                        update_counts = self.data_manager.update_database_incremental(filename)
                        self.data_status_var.set(f"Database updated: +{update_counts['sales_new']} sales, +{update_counts['inventory_new']} items, {update_counts['inventory_updated']} updated")
                    else:
                        # Create/recreate database
                        self.data_manager.create_database(filename)
                        self.data_status_var.set("Database created/recreated")
                    
                    # Load data from database
                    self.sales_data = self.data_manager.get_sales_data_from_db()
                    inventory_dict = self.data_manager.get_inventory_data_from_db()
                    
                    # Convert inventory to DataFrame
                    if inventory_dict:
                        self.inventory_data = pd.DataFrame.from_dict(inventory_dict, orient='index')
                        self.inventory_data.reset_index(inplace=True)
                        
                        # Rename the index column to 'full_name' since it contains the full_name values
                        self.inventory_data.rename(columns={'index': 'full_name'}, inplace=True)
                        
                        # Ensure proper data types for numeric columns
                        numeric_columns = ['qty_on_hand', 'qty_on_order', 'qty_on_sales_order', 'reorder_point', 
                                         'maximum', 'min_lot', 'round_to', 'purchase_cost', 'average_cost']
                        for col in numeric_columns:
                            if col in self.inventory_data.columns:
                                self.inventory_data[col] = pd.to_numeric(self.inventory_data[col], errors='coerce')
                        
                        # Debug: Print inventory data info after processing
                        print(f"Debug: Inventory data shape after processing: {self.inventory_data.shape}")
                        print(f"Debug: Inventory data columns after processing: {list(self.inventory_data.columns)}")
                        print(f"Debug: Duplicate columns check: {self.inventory_data.columns[self.inventory_data.columns.duplicated()].tolist()}")
                        print(f"Debug: full_name column type: {type(self.inventory_data['full_name'])}")
                        print(f"Debug: full_name column shape: {self.inventory_data['full_name'].shape if hasattr(self.inventory_data['full_name'], 'shape') else 'N/A'}")
                        print(f"Debug: full_name column sample: {self.inventory_data['full_name'].head(3).tolist() if hasattr(self.inventory_data['full_name'], 'head') else 'N/A'}")
                    else:
                        self.inventory_data = pd.DataFrame()
                    
                    # Get database stats
                    stats = self.data_manager.get_database_stats()
                    self.data_status_var.set(f"Database: {stats['sales_records']:,} sales, {stats['inventory_items']} items, {stats['vendors']} vendors")
                    
                    # Show detailed database info with improved date range
                    if stats['sales_date_range'][0] and stats['sales_date_range'][1]:
                        # Convert to datetime for better formatting
                        try:
                            start_date = pd.to_datetime(stats['sales_date_range'][0]).strftime('%Y-%m-%d')
                            end_date = pd.to_datetime(stats['sales_date_range'][1]).strftime('%Y-%m-%d')
                            date_range = f"{start_date} to {end_date}"
                        except:
                            date_range = f"{stats['sales_date_range'][0]} to {stats['sales_date_range'][1]}"
                    else:
                        date_range = "No date range"
                    
                    self.db_stats_var.set(f"Date Range: {date_range} | Active Items: {stats['active_items']}")
                    
                    # Initialize dashboard
                    self._initialize_dashboard()
                    
                else:
                # Use Excel directly (legacy mode)
                    if self.load_all_data_var.get():
                        self.sales_data = self.data_manager.load_all_sales_data(filename)
                    else:
                        self.sales_data = self.data_manager.load_sales_data_efficient(filename, max_rows=10000000)  # Load all data
                    inventory_dict = self.data_manager.load_inventory_data_efficient(filename)
                    
                    # Convert dictionary to DataFrame and reset index to make item names a column
                    if inventory_dict:
                        self.inventory_data = pd.DataFrame.from_dict(inventory_dict, orient='index')
                        self.inventory_data.reset_index(inplace=True)
                        
                        # Rename the index column to 'full_name' since it contains the full_name values
                        self.inventory_data.rename(columns={'index': 'full_name'}, inplace=True)
                        
                        # Ensure proper data types for numeric columns
                        numeric_columns = ['qty_on_hand', 'qty_on_order', 'qty_on_sales_order', 'reorder_point', 
                                         'maximum', 'min_lot', 'round_to', 'purchase_cost', 'average_cost']
                        for col in numeric_columns:
                            if col in self.inventory_data.columns:
                                self.inventory_data[col] = pd.to_numeric(self.inventory_data[col], errors='coerce')
                        

                    else:
                        self.inventory_data = pd.DataFrame()
                    
                    self.data_status_var.set(f"Excel loaded: {len(self.sales_data)} sales records, {len(self.inventory_data)} items")
                    
                    # Initialize dashboard
                    self._initialize_dashboard()
                
                # Get available vendors and update dropdown
                vendors = self.data_manager.get_available_vendors(filename)
                
                # Update vendor combo with available vendors
                if hasattr(self, 'vendor_combo') and self.vendor_combo:
                    self.vendor_combo['values'] = ["All"] + list(vendors)
                    self.vendor_combo.set("All")  # Reset to "All"
                
                # Update purchase orders vendor combo with available vendors
                if hasattr(self, 'po_vendor_combo') and self.po_vendor_combo:
                    self.po_vendor_combo['values'] = ["All"] + list(vendors)
                    self.po_vendor_combo.set("All")  # Reset to "All"
                
                # Update supplier performance vendor combo if it exists
                if hasattr(self, 'supplier_vendor_combo') and self.supplier_vendor_combo:
                    self.supplier_vendor_combo['values'] = ["All"] + list(vendors)
                    self.supplier_vendor_combo.set("All")  # Reset to "All"
                
                # Save current state after successful data load
                self.last_loaded_file = filename
                self.last_use_database = self.use_database_var.get()
                self.last_incremental_update = self.incremental_update_var.get()
                self.last_load_all_data = self.load_all_data_var.get()
                self.save_state()
                
                # Clear auto-load status
                self.auto_load_status_var.set("")
                

                
            except Exception as e:
                self.data_status_var.set("Error loading data")
                messagebox.showerror("Error", f"Error loading data: {str(e)}")
        
        threading.Thread(target=load_data_thread, daemon=True).start()
    
    def _initialize_dashboard(self):
        """Initialize the real-time dashboard"""
        try:
            # Find the dashboard tab
            dashboard_tab = None
            for i in range(self.notebook.index('end')):
                if self.notebook.tab(i, 'text') == 'Real-Time Dashboard':
                    dashboard_tab = self.notebook.select(i)
                    break
            
            if dashboard_tab:
                # Clear existing content
                for widget in dashboard_tab.winfo_children():
                    widget.destroy()
                
                # Create new dashboard
                self.dashboard = RealTimeDashboard(
                    dashboard_tab, 
                    self.data_manager, 
                    self.forecast_engine, 
                    self.pricing_analyzer
                )
                self.dashboard.update_data(self.sales_data, self.inventory_data)
                
        except Exception as e:
            print(f"Error initializing dashboard: {e}")
        
    def clear_cache_and_reload(self):
        """Clear cache and reload data"""
        def clear_cache_thread():
            try:
                self.data_status_var.set("Clearing cache...")
                self.root.update()
                
                # Clear cache files
                cache_dir = Path("cache")
                if cache_dir.exists():
                    for cache_file in cache_dir.glob("*.pkl"):
                        try:
                            cache_file.unlink()
                            print(f"Deleted cache file: {cache_file}")
                        except Exception as e:
                            print(f"Error deleting {cache_file}: {e}")
                
                self.data_status_var.set("Cache cleared. Loading fresh data...")
                self.root.update()
                
                # Reload data
                self.load_data()
                
            except Exception as e:
                self.data_status_var.set("Error clearing cache")
                messagebox.showerror("Error", f"Error clearing cache: {str(e)}")
        
        threading.Thread(target=clear_cache_thread, daemon=True).start()
        
    def generate_forecast(self):
        """Generate forecast"""
        def forecast_thread():
            try:
                # Reset progress
                self.progress_var.set(0)
                self.progress_label.config(text="Starting forecast generation...")
                self.root.update_idletasks()
                
                filename = self.file_var.get()
                if not filename or not os.path.exists(filename):
                    messagebox.showerror("Error", "Please select a valid Excel file")
                    return
                
                # Update engine parameters
                self.forecast_engine.forecast_period = int(self.period_var.get())
                self.forecast_engine.alpha = 0.3
                
                # Check if vendor-specific loading is requested
                selected_vendor = self.vendor_var.get()
                
                if selected_vendor == "All":
                    # Use database data if available, otherwise load from Excel
                    if self.sales_data is None or self.inventory_data is None:
                        if self.use_database_var.get() and self.data_manager.db_path.exists():
                            self.sales_data = self.data_manager.get_sales_data_from_db()
                            inventory_dict = self.data_manager.get_inventory_data_from_db()
                            
                            # Convert dictionary to DataFrame safely
                            if isinstance(inventory_dict, dict) and inventory_dict:
                                self.inventory_data = pd.DataFrame.from_dict(inventory_dict, orient='index')
                                self.inventory_data.reset_index(inplace=True)
                                self.inventory_data.rename(columns={'index': 'full_name'}, inplace=True)
                            else:
                                # Create a minimal DataFrame if no inventory data
                                self.inventory_data = pd.DataFrame({'full_name': [], 'sku': []})
                        else:
                            # Fall back to Excel loading
                            if self.load_all_data_var.get():
                                self.sales_data = self.data_manager.load_all_sales_data(filename)
                            else:
                                self.sales_data = self.data_manager.load_sales_data_efficient(filename, max_rows=1000000)
                            inventory_dict = self.data_manager.load_inventory_data_efficient(filename)
                            
                            # Convert dictionary to DataFrame safely
                            if isinstance(inventory_dict, dict) and inventory_dict:
                                self.inventory_data = pd.DataFrame.from_dict(inventory_dict, orient='index')
                                self.inventory_data.reset_index(inplace=True)
                                self.inventory_data.rename(columns={'index': 'full_name'}, inplace=True)
                            else:
                                # Create a minimal DataFrame if no inventory data
                                self.inventory_data = pd.DataFrame({'full_name': [], 'sku': []})
                    else:
                        # Load vendor-specific data
                        if self.use_database_var.get() and self.data_manager.db_path.exists():
                            self.sales_data = self.data_manager.get_sales_data_from_db(vendor=selected_vendor)
                            inventory_dict = self.data_manager.get_inventory_data_from_db(vendor=selected_vendor)
                            
                            # Convert dictionary to DataFrame safely
                            if isinstance(inventory_dict, dict) and inventory_dict:
                                self.inventory_data = pd.DataFrame.from_dict(inventory_dict, orient='index')
                                self.inventory_data.reset_index(inplace=True)
                                self.inventory_data.rename(columns={'index': 'full_name'}, inplace=True)
                            else:
                                # Create a minimal DataFrame if no inventory data
                                self.inventory_data = pd.DataFrame({'full_name': [], 'sku': []})
                        else:
                            # Fall back to Excel loading
                            if self.load_all_data_var.get():
                                self.sales_data = self.data_manager.load_sales_data_by_vendor(filename, selected_vendor, max_rows=1000000)
                            else:
                                self.sales_data = self.data_manager.load_sales_data_by_vendor(filename, selected_vendor, max_rows=100000)
                            inventory_dict = self.data_manager.load_inventory_data_by_vendor(filename, selected_vendor)
                            
                            # Convert dictionary to DataFrame safely
                            if isinstance(inventory_dict, dict) and inventory_dict:
                                self.inventory_data = pd.DataFrame.from_dict(inventory_dict, orient='index')
                                self.inventory_data.reset_index(inplace=True)
                                self.inventory_data.rename(columns={'index': 'full_name'}, inplace=True)
                            else:
                                # Create a minimal DataFrame if no inventory data
                                self.inventory_data = pd.DataFrame({'full_name': [], 'sku': []})
                
                if len(self.sales_data) == 0:
                    messagebox.showwarning("Warning", f"No sales data found for vendor: {selected_vendor}")
                    return
                
                # Generate forecast
                # Map method string to ForecastMethod enum
                method_map = {
                    "weighted_average": ForecastMethod.WEIGHTED_AVERAGE,
                    "exponential_smoothing": ForecastMethod.EXPONENTIAL_SMOOTHING,
                    "linear": ForecastMethod.LINEAR,
                    "moving_average": ForecastMethod.MOVING_AVERAGE,
                    "seasonal": ForecastMethod.SEASONAL,
                    "random_forest": ForecastMethod.RANDOM_FOREST,
                    "exponential": ForecastMethod.EXPONENTIAL,
                    "all": ForecastMethod.ALL
                }
                method = method_map.get(self.method_var.get(), ForecastMethod.WEIGHTED_AVERAGE)
                
                # Basic debug information
                print(f"Debug: Sales data shape: {self.sales_data.shape}")
                print(f"Debug: Inventory data shape: {self.inventory_data.shape}")
                
                # Filter inventory data for vendor-specific forecast
                if selected_vendor and selected_vendor != "All":
                    vendor_inventory = self.inventory_data[self.inventory_data['vendor'] == selected_vendor].copy()
                    print(f"Debug: Filtered inventory for {selected_vendor}: {len(vendor_inventory)} items")
                else:
                    vendor_inventory = self.inventory_data
                    print(f"Debug: Using all inventory items: {len(vendor_inventory)} items")
                
                # Progress callback function with thread safety
                def update_progress(progress):
                    try:
                        # Use after() to schedule GUI updates on the main thread
                        self.root.after(0, lambda: self.progress_var.set(progress))
                        self.root.after(0, lambda: self.progress_label.config(text=f"Processing: {progress:.1f}%"))
                        self.root.after(0, self.root.update_idletasks)
                    except Exception as e:
                        # Silently ignore widget errors to prevent crashes
                        pass
                
                self.forecast_results = self.forecast_engine.generate_forecast(
                    sales_data=self.sales_data,
                    items=vendor_inventory,
                    method=method,
                    progress_callback=update_progress,
                    active_items_only=self.active_items_only_var.get()
                )
                
                print(f"Debug: Forecast results count: {len(self.forecast_results)}")
                
                # Cache the forecast results for this vendor
                self.cache_forecast(selected_vendor, self.forecast_results)
                
                # Update results display
                self.update_forecast_display()
                
                # Update progress to completion
                self.progress_var.set(100)
                self.progress_label.config(text=f"Forecast completed: {len(self.forecast_results)} items for {selected_vendor}")
                self.root.update_idletasks()
                
                messagebox.showinfo("Success", f"Forecast completed: {len(self.forecast_results)} items for {selected_vendor}")
                
            except Exception as e:
                import traceback
                error_details = f"Error generating forecast: {str(e)}\n\nFull traceback:\n{traceback.format_exc()}"
                print(f"DEBUG: {error_details}")  # Print to console for debugging
                messagebox.showerror("Error", f"Error generating forecast: {str(e)}")
        
        threading.Thread(target=forecast_thread, daemon=True).start()
    
    def generate_forecast_all_items(self):
        """Generate forecast for all items in the inventory"""
        def forecast_all_thread():
            try:
                # Reset progress
                self.progress_var.set(0)
                self.progress_label.config(text="Starting forecast generation for all items...")
                self.root.update_idletasks()
                
                filename = self.file_var.get()
                if not filename or not os.path.exists(filename):
                    messagebox.showerror("Error", "Please select a valid Excel file")
                    return
                
                # Update engine parameters
                self.forecast_engine.forecast_period = int(self.period_var.get())
                self.forecast_engine.alpha = 0.3
                
                # Load all data regardless of vendor filter
                if self.sales_data is None or self.inventory_data is None:
                    if self.use_database_var.get() and self.data_manager.db_path.exists():
                        self.sales_data = self.data_manager.get_sales_data_from_db()
                        inventory_dict = self.data_manager.get_inventory_data_from_db()
                        
                        # Convert dictionary to DataFrame safely
                        if isinstance(inventory_dict, dict) and inventory_dict:
                            self.inventory_data = pd.DataFrame.from_dict(inventory_dict, orient='index')
                            self.inventory_data.reset_index(inplace=True)
                            self.inventory_data.rename(columns={'index': 'full_name'}, inplace=True)
                        else:
                            # Create a minimal DataFrame if no inventory data
                            self.inventory_data = pd.DataFrame({'full_name': [], 'sku': []})
                    else:
                        # Load all data from Excel
                        if self.load_all_data_var.get():
                            self.sales_data = self.data_manager.load_all_sales_data(filename)
                        else:
                            self.sales_data = self.data_manager.load_sales_data_efficient(filename, max_rows=1000000)
                        inventory_dict = self.data_manager.load_inventory_data_efficient(filename)
                        
                        # Convert dictionary to DataFrame safely
                        if isinstance(inventory_dict, dict) and inventory_dict:
                            self.inventory_data = pd.DataFrame.from_dict(inventory_dict, orient='index')
                            self.inventory_data.reset_index(inplace=True)
                            self.inventory_data.rename(columns={'index': 'full_name'}, inplace=True)
                        else:
                            # Create a minimal DataFrame if no inventory data
                            self.inventory_data = pd.DataFrame({'full_name': [], 'sku': []})
                
                if len(self.sales_data) == 0:
                    messagebox.showwarning("Warning", "No sales data found")
                    return
                
                if len(self.inventory_data) == 0:
                    messagebox.showwarning("Warning", "No inventory data found")
                    return
                
                # Generate forecast for all items
                # Map method string to ForecastMethod enum
                method_map = {
                    "weighted_average": ForecastMethod.WEIGHTED_AVERAGE,
                    "exponential_smoothing": ForecastMethod.EXPONENTIAL_SMOOTHING,
                    "linear": ForecastMethod.LINEAR,
                    "moving_average": ForecastMethod.MOVING_AVERAGE,
                    "seasonal": ForecastMethod.SEASONAL,
                    "random_forest": ForecastMethod.RANDOM_FOREST,
                    "exponential": ForecastMethod.EXPONENTIAL,
                    "all": ForecastMethod.ALL
                }
                method = method_map.get(self.method_var.get(), ForecastMethod.WEIGHTED_AVERAGE)
                
                # Progress callback function with thread safety
                def update_progress(progress):
                    try:
                        # Use after() to schedule GUI updates on the main thread
                        self.root.after(0, lambda: self.progress_var.set(progress))
                        self.root.after(0, lambda: self.progress_label.config(text=f"Processing all items: {progress:.1f}%"))
                        self.root.after(0, self.root.update_idletasks)
                    except Exception as e:
                        # Silently ignore widget errors to prevent crashes
                        pass
                
                self.forecast_results = self.forecast_engine.generate_forecast(
                    sales_data=self.sales_data,
                    items=self.inventory_data,
                    method=method,
                    progress_callback=update_progress,
                    active_items_only=self.active_items_only_var.get()
                )
                
                print(f"Debug: Forecast results count for all items: {len(self.forecast_results)}")
                
                # Cache the forecast results for "All" vendor
                self.cache_forecast("All", self.forecast_results)
                
                # Update results display
                self.update_forecast_display()
                
                # Update progress to completion
                self.progress_var.set(100)
                self.progress_label.config(text=f"Forecast completed: {len(self.forecast_results)} items processed")
                self.root.update_idletasks()
                
                messagebox.showinfo("Success", f"Forecast completed for all items: {len(self.forecast_results)} items processed")
                
            except Exception as e:
                import traceback
                error_details = f"Error generating forecast for all items: {str(e)}\n\nFull traceback:\n{traceback.format_exc()}"
                print(f"DEBUG: {error_details}")  # Print to console for debugging
                messagebox.showerror("Error", f"Error generating forecast for all items: {str(e)}")
        
        threading.Thread(target=forecast_all_thread, daemon=True).start()
        
    def generate_pricing_analysis(self):
        """Generate pricing analysis"""
        def pricing_thread():
            try:
                filename = self.file_var.get()
                if not filename or not os.path.exists(filename):
                    messagebox.showerror("Error", "Please select a valid Excel file")
                    return
                
                # Check if vendor-specific loading is requested
                selected_vendor = self.vendor_var.get()
                
                if selected_vendor == "All":
                    # Use existing data or load all data
                    if self.sales_data is None or self.inventory_data is None:
                        if self.load_all_data_var.get():
                            self.sales_data = self.data_manager.load_all_sales_data(filename)
                        else:
                            self.sales_data = self.data_manager.load_sales_data_efficient(filename, max_rows=1000000)
                        inventory_dict = self.data_manager.load_inventory_data_efficient(filename)
                        # Convert dictionary to DataFrame and reset index to make item names a column
                        self.inventory_data = pd.DataFrame.from_dict(inventory_dict, orient='index')
                        self.inventory_data.reset_index(inplace=True)
                        
                        # Rename the index column to 'full_name' since it contains the full_name values
                        self.inventory_data.rename(columns={'index': 'full_name'}, inplace=True)
                else:
                    # Load vendor-specific data
                    if self.load_all_data_var.get():
                        self.sales_data = self.data_manager.load_sales_data_by_vendor(filename, selected_vendor, max_rows=1000000)
                    else:
                        self.sales_data = self.data_manager.load_sales_data_by_vendor(filename, selected_vendor, max_rows=100000)
                    inventory_dict = self.data_manager.load_inventory_data_by_vendor(filename, selected_vendor)
                    # Convert dictionary to DataFrame and reset index to make item names a column
                    self.inventory_data = pd.DataFrame.from_dict(inventory_dict, orient='index')
                    self.inventory_data.reset_index(inplace=True)
                    
                    # Rename the index column to 'full_name' since it contains the full_name values
                    self.inventory_data.rename(columns={'index': 'full_name'}, inplace=True)
                
                if len(self.sales_data) == 0:
                    messagebox.showwarning("Warning", f"No sales data found for vendor: {selected_vendor}")
                    return
                
                # Calculate ABC classification
                abc_classification = self.forecast_engine.calculate_abc_classification(self.sales_data, self.inventory_data)
                
                # Generate pricing recommendations
                self.pricing_recommendations = self.pricing_analyzer.generate_pricing_report(
                    self.sales_data, self.inventory_data, abc_classification
                )
                
                # Filter by ABC class if specified
                if self.abc_filter_var.get() != "All":
                    self.pricing_recommendations = [r for r in self.pricing_recommendations 
                                                  if r.tier == self.abc_filter_var.get()]
                
                # Filter by confidence
                min_confidence = float(self.confidence_var.get()) / 100
                self.pricing_recommendations = [r for r in self.pricing_recommendations 
                                              if r.confidence >= min_confidence]
                
                # Update results display
                self.update_pricing_display()
                
                messagebox.showinfo("Success", f"Pricing analysis completed: {len(self.pricing_recommendations)} recommendations for {selected_vendor}")
                
            except Exception as e:
                messagebox.showerror("Error", f"Error generating pricing analysis: {str(e)}")
        
        threading.Thread(target=pricing_thread, daemon=True).start()
        
    def update_forecast_display(self):
        """Update the forecast results treeview - match VBA ItemDetail format exactly"""
        # Clear existing items
        for item in self.forecast_tree.get_children():
            self.forecast_tree.delete(item)
        
        total_cost = 0.0
        
        # Add new results
        for result in self.forecast_results:
            # Find the corresponding inventory item to get business rules
            inventory_item = None
            if self.inventory_data is not None:
                item_match = self.inventory_data[self.inventory_data['full_name'] == result.item_name]
                if not item_match.empty:
                    inventory_item = item_match.iloc[0]
            
            # Calculate derived values from available data
            # Use stockout-adjusted average daily sales instead of raw forecast
            avg_quantity = self._calculate_avg_daily_sales(result.item_name, inventory_item)
            forecast_qty = result.quantities[0] if result.quantities else 0
            
            # Determine active/special flags
            is_active = bool(inventory_item.get('is_active', True)) if inventory_item is not None else True
            desc_lc = str(inventory_item.get('purchase_desc', '')).lower() if inventory_item is not None else ''
            is_special = 'special' in desc_lc

            # Apply business logic for suggested quantity using expected sales over selected period
            expected_sales = max(0, avg_quantity * int(self.period_var.get()))
            # For inactive or special items, do not plan to forecast demand; cover SO only (handled inside calc as well)
            expected_sales_for_calc = 0 if (not is_active or is_special) else expected_sales
            suggested_qty = self._calculate_suggested_quantity(
                expected_sales_for_calc, inventory_item, result.abc_class
            )
            
            # Get inventory data for display
            item_description = inventory_item.get('purchase_desc', '') if inventory_item is not None else ''
            purchase_price = inventory_item.get('purchase_cost', 0) if inventory_item is not None else 0
            qty_on_hand = inventory_item.get('qty_on_hand', 0) if inventory_item is not None else 0
            qty_on_order = inventory_item.get('qty_on_order', 0) if inventory_item is not None else 0
            qty_on_sales_order = inventory_item.get('qty_on_sales_order', 0) if inventory_item is not None else 0
            # Calculate ROP/Min/Max using adjusted ADS
            calc_rop, calc_min, calc_max = self._calculate_reorder_min_max(
                result.item_name, inventory_item, result.abc_class, int(self.period_var.get())
            ) if inventory_item is not None else (0, 0, 0)
            reorder_point = calc_rop
            min_lot = inventory_item.get('min_lot', 1) if inventory_item is not None else 1
            round_to = inventory_item.get('round_to', 1) if inventory_item is not None else 1
            # Expected sales for the selected period are based on avg daily sales
            # Display expected sales as 0 for inactive/special to avoid inflating needs
            expected_sales = 0 if (not is_active or is_special) else max(0, avg_quantity * int(self.period_var.get()))
            actual_qty = suggested_qty  # Use suggested quantity as actual quantity
            override_qty = 0  # Default to 0, user can edit
            total_purchase_price = suggested_qty * purchase_price
            
            # Calculate days on hand
            days_on_hand = self._calculate_days_on_hand(inventory_item, avg_quantity)
            
            # Calculate days until stockout (when total available inventory reaches reorder point)
            days_until_stockout = 0
            total_available = qty_on_hand + qty_on_order - qty_on_sales_order
            
            if avg_quantity > 0 and total_available > reorder_point:
                days_until_stockout = (total_available - reorder_point) / avg_quantity
            elif avg_quantity > 0 and total_available <= reorder_point:
                days_until_stockout = 0  # Already at or below reorder point
            else:
                days_until_stockout = 999  # No sales activity or no inventory
            
            # Add to total cost
            total_cost += total_purchase_price
            
            # Determine color based on inventory status
            # Red: Under 30 days on hand
            # Green: Within proper on-hand and reorder point values
            # Yellow: Need attention (between red and green)
            color_tag = "normal"
            if days_on_hand < 30:
                color_tag = "red"
            elif days_on_hand >= 30 and days_on_hand <= 90 and total_available >= reorder_point:
                color_tag = "green"
            else:
                color_tag = "yellow"
            
            exclude_symbol = "\u2611" if result.item_name in self.excluded_items_forecast else "\u2610"
            vendor_name = inventory_item.get('vendor', '') if inventory_item is not None else ''
            item_id = self.forecast_tree.insert('', 'end', values=(
                exclude_symbol,
                result.item_name,  # Item Number
                item_description,  # Description
                vendor_name,       # Vendor
                result.abc_class,  # ABC
                f"${purchase_price:.2f}",  # Purchase Price
                f"{qty_on_hand:.0f}",  # On Hand
                f"{qty_on_order:.0f}",  # On Order
                f"{avg_quantity:.2f}",  # Avg Daily Sales
                f"{days_on_hand:.1f}",  # Days On Hand
                f"{days_until_stockout:.1f}" if days_until_stockout < 999 else "N/A",  # Days Until Stockout
                f"{reorder_point:.0f}",  # Reorder Point (calculated)
                f"{calc_min:.0f}",  # Min Level (calculated)
                f"{calc_max:.0f}",  # Max Level (calculated)
                f"{min_lot:.0f}",  # Min Lot
                f"{round_to:.0f}",  # Round To
                f"{expected_sales:.0f}",  # Expected Sales
                f"{suggested_qty:.0f}",  # Suggested Qty
                f"{actual_qty:.0f}",  # Actual Qty
                f"{override_qty:.0f}",  # Override Qty
                f"${total_purchase_price:.2f}"  # Total Purchase Price
            ), tags=(color_tag,))
        self.update_forecast_summary()
    
    def sort_forecast_tree(self, column):
        """Sort the forecast treeview by the specified column"""
        # Get all items from the tree
        items = [(self.forecast_tree.set(item, column), item) for item in self.forecast_tree.get_children('')]
        
        # Determine sort direction
        if self.forecast_sort_column == column:
            self.forecast_sort_reverse = not self.forecast_sort_reverse
        else:
            self.forecast_sort_reverse = False
        
        self.forecast_sort_column = column
        
        # Sort items
        items.sort(reverse=self.forecast_sort_reverse, key=lambda x: self._convert_to_sortable_value(x[0]))
        
        # Rearrange items in the tree
        for index, (val, item) in enumerate(items):
            self.forecast_tree.move(item, '', index)
    
    def on_forecast_tree_click(self, event):
        try:
            region = self.forecast_tree.identify('region', event.x, event.y)
            if region != 'cell':
                return
            col = self.forecast_tree.identify_column(event.x)
            if col != '#1':
                return
            rowid = self.forecast_tree.identify_row(event.y)
            if not rowid:
                return
            values = list(self.forecast_tree.item(rowid, 'values'))
            if len(values) < 2:
                return
            item_name = values[1]
            if item_name in self.excluded_items_forecast:
                self.excluded_items_forecast.remove(item_name)
                values[0] = '\u2610'
            else:
                self.excluded_items_forecast.add(item_name)
                values[0] = '\u2611'
            self.forecast_tree.item(rowid, values=values)
            # Persist exclusions keyed by current vendor selection
            vendor = self.vendor_var.get() if hasattr(self, 'vendor_var') else 'All'
            self.excluded_forecast_by_vendor[vendor] = sorted(list(self.excluded_items_forecast))
            self.save_exclusions()
            self.update_forecast_summary()
        except Exception:
            pass
    
    def _convert_to_sortable_value(self, value):
        """Convert string value to appropriate type for sorting"""
        if value.startswith('$'):
            try:
                return float(value.replace('$', '').replace(',', ''))
            except:
                return 0.0
        elif value == 'N/A':
            return float('inf')
        elif value in ('\u2610', '\u2611'):
            return 0 if value == '\u2610' else 1
        else:
            try:
                return float(value.replace(',', ''))
            except:
                return value.lower()
    
    def sort_analytics_tree(self, tree, column):
        """Sort analytics tree by column"""
        items = [(tree.set(item, column), item) for item in tree.get_children('')]
        
        # Sort items
        items.sort(key=lambda x: self._convert_to_sortable_value(x[0]))
        
        # Rearrange items in sorted positions
        for index, (val, item) in enumerate(items):
            tree.move(item, '', index)
    
    def update_forecast_summary(self):
        try:
            included_results = [r for r in self.forecast_results if r.item_name not in self.excluded_items_forecast]
            total_items = len(included_results)
            abc_counts = {'A': 0, 'B': 0, 'C': 0}
            total_confidence = 0.0
            high_priority_count = 0
            for r in included_results:
                abc_counts[r.abc_class] = abc_counts.get(r.abc_class, 0) + 1
                total_confidence += r.confidence
                if r.abc_class == 'A':
                    high_priority_count += 1
            avg_confidence = (total_confidence / total_items * 100) if total_items > 0 else 0
            total_cost = 0.0
            for item in self.forecast_tree.get_children():
                vals = self.forecast_tree.item(item, 'values')
                if not vals:
                    continue
                if vals[0] == '\u2611':
                    continue
                try:
                    price_str = vals[-1]
                    price = float(price_str.replace('$', '').replace(',', ''))
                    total_cost += price
                except Exception:
                    continue
            self.summary_vars['total_items'].set(f"Total Items: {total_items}")
            self.summary_vars['abc_distribution'].set(f"ABC Distribution: A:{abc_counts['A']}, B:{abc_counts['B']}, C:{abc_counts['C']}")
            self.summary_vars['total_cost'].set(f"Total Estimated Purchase Cost: ${total_cost:.2f}")
            self.summary_vars['avg_confidence'].set(f"Average Confidence: {avg_confidence:.1f}%")
            self.summary_vars['high_priority'].set(f"High Priority Items (A Class): {high_priority_count}")
        except Exception:
            pass
    
    def _calculate_suggested_quantity(self, forecast_qty, inventory_item, abc_class):
        """Calculate suggested quantity: order the shortfall if expected sales over the period exceed remaining inventory."""
        # Treat forecast_qty parameter as expected sales over the selected period
        expected_sales = max(0, float(forecast_qty))

        if inventory_item is None:
            # Without inventory context, suggest up to expected sales rounded up
            return max(0, math.ceil(expected_sales))
        
        # Get inventory and packaging constraints
        min_lot = inventory_item.get('min_lot', 1)
        round_to = inventory_item.get('round_to', 1)
        qty_on_hand = inventory_item.get('qty_on_hand', 0)
        qty_on_order = inventory_item.get('qty_on_order', 0)
        qty_on_sales_order = inventory_item.get('qty_on_sales_order', 0)
        
        # Remaining inventory available during the period
        total_available = qty_on_hand + qty_on_order - qty_on_sales_order
        total_available = max(0, total_available)

        # Shortfall logic: suggest only the amount by which expected sales exceed remaining inventory
        shortfall = expected_sales - total_available
        suggested = max(0, shortfall)
        
        # Apply minimum lot size
        if min_lot > 0 and suggested > 0:
            suggested = max(suggested, min_lot)
        
        # Apply rounding up to the nearest multiple
        if round_to > 1 and suggested > 0:
            suggested = math.ceil(suggested / round_to) * round_to
        
        return max(0, suggested)

    def _calculate_reorder_min_max(self, item_name, inventory_item, abc_class, period_days):
        """Compute reorder point, min level, and max level using adjusted ADS.
        - Reorder Point = ADS * (Lead Time + Safety Stock Days)
        - Min Level = Reorder Point
        - Max Level = ADS * (Lead Time + Safety Stock Days + Review Period)
        Applies rounding per 'round_to'. Inactive or special items return zeros.
        """
        try:
            if inventory_item is None:
                return 0, 0, 0

            is_active = bool(inventory_item.get('is_active', True))
            desc_lc = str(inventory_item.get('purchase_desc', '')).lower()
            is_special = 'special' in desc_lc
            if not is_active or is_special:
                return 0, 0, 0

            round_to = max(1, int(inventory_item.get('round_to', 1)))

            # Use stockout-adjusted ADS
            ads = self._calculate_avg_daily_sales(item_name, inventory_item)
            if ads <= 0:
                return 0, 0, 0

            # Parameters (can be made configurable)
            lead_time_days = int(inventory_item.get('lead_time_days', 14))
            review_period_days = int(period_days) if period_days and period_days > 0 else 30
            safety_stock_days_map = {'A': 10, 'B': 7, 'C': 5}
            safety_stock_days = int(safety_stock_days_map.get(str(abc_class), 7))

            rop = ads * (lead_time_days + safety_stock_days)
            min_level = rop
            max_level = ads * (lead_time_days + safety_stock_days + review_period_days)

            # Apply rounding up to nearest pack
            rop = math.ceil(max(0, rop) / round_to) * round_to
            min_level = math.ceil(max(0, min_level) / round_to) * round_to
            max_level = math.ceil(max(0, max_level) / round_to) * round_to

            return int(rop), int(min_level), int(max_level)
        except Exception:
            return 0, 0, 0
    
    def _calculate_avg_daily_sales(self, item_name, inventory_item=None):
        """Calculate stockout-adjusted average daily sales.
        Excludes long zero-sale streaks (assumed out-of-stock) from the denominator.
        For vendor-specific handling (e.g., Yellotools), use a shorter threshold."""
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
            # If no quantity column, count transactions as quantity of 1
            total_quantity = len(item_sales)
        else:
            total_quantity = item_sales[qty_column].sum()
        
        # Find date column
        date_column = None
        for col in ['TxnDate', 'date', 'transaction_date']:
            if col in item_sales.columns:
                date_column = col
                break
        
        if date_column is None:
            # If no date column, assume 365 days
            days = 365
        else:
            # Calculate the date range
            try:
                item_sales[date_column] = pd.to_datetime(item_sales[date_column], errors='coerce')
                item_sales = item_sales.dropna(subset=[date_column])
                
                if len(item_sales) == 0:
                    return 0
                
                min_date = item_sales[date_column].min()
                max_date = item_sales[date_column].max()
                days = (max_date - min_date).days + 1
                
                # Ensure minimum of 30 days to avoid division by very small numbers
                days = max(days, 30)
            except:
                days = 365
        
        # Build continuous daily series to detect zero-sale streaks (possible OOS)
        try:
            # Aggregate to daily quantities
            daily = item_sales.groupby(item_sales[date_column].dt.date)[qty_column].sum()
            if daily.empty:
                return 0
            # Reindex to full date range
            full_index = pd.date_range(start=min(item_sales[date_column]).date(), end=max(item_sales[date_column]).date(), freq='D')
            daily = daily.reindex(full_index, fill_value=0)

            # Determine threshold for excluding long zero streaks
            # Global threshold: treat zero-sale streaks of 30+ days as out-of-stock
            stockout_threshold = 30

            # Identify zero streaks and exclude those >= threshold from denominator
            zero_mask = daily <= 0
            # Run-length encoding via change points
            change_points = zero_mask.ne(zero_mask.shift()).cumsum()
            group_sizes = change_points.groupby(change_points).transform('size')
            exclude_mask = zero_mask & (group_sizes >= stockout_threshold)

            # Compute variants of ADS for robustness
            total_days_full = len(daily)
            total_quantity_full = float(daily.sum())
            raw_avg = (total_quantity_full / total_days_full) if total_days_full > 0 else 0

            # Recent window average (last 365 days)
            recent_window = 365
            if total_days_full < recent_window:
                recent_window = total_days_full
            recent_series = daily.tail(recent_window)
            recent_avg = float(recent_series.sum()) / float(recent_window) if recent_window > 0 else 0

            # In-stock adjusted average
            in_stock_days = int((~exclude_mask).sum())
            if in_stock_days <= 0:
                in_stock_days = 1
            in_stock_avg = float(total_quantity_full) / float(in_stock_days)

            # Guardrail: require a minimum number of non-zero sale days to trust in-stock method
            nonzero_sale_days = int((daily > 0).sum())
            min_sale_days_required = 10
            if nonzero_sale_days < min_sale_days_required:
                in_stock_avg = raw_avg

            # Blend with conservative cap to avoid inflation on sparse items
            baseline = max(raw_avg, recent_avg)
            cap_multiplier = 2.0
            capped_in_stock = min(in_stock_avg, baseline * cap_multiplier)
            avg_daily_sales = max(0.0, capped_in_stock)
            return avg_daily_sales
        except Exception:
            # Fallback to simple average if any issue
            avg_daily_sales = total_quantity / days
            return avg_daily_sales
    
    def _calculate_days_on_hand(self, inventory_item, avg_daily_sales):
        """Calculate days on hand based on current inventory and average daily sales"""
        if inventory_item is None:
            return 0
        
        if avg_daily_sales <= 0:
            # If no sales activity, return a high value to indicate no immediate need
            return 999
        
        qty_on_hand = inventory_item.get('qty_on_hand', 0)
        qty_on_order = inventory_item.get('qty_on_order', 0)
        qty_on_sales_order = inventory_item.get('qty_on_sales_order', 0)
        
        # Total available inventory (on hand + on order - committed to sales)
        total_available = qty_on_hand + qty_on_order - qty_on_sales_order
        
        # Ensure we don't have negative inventory
        total_available = max(0, total_available)
        
        if avg_daily_sales > 0:
            days_on_hand = total_available / avg_daily_sales
            
            # Return actual calculated days on hand without artificial cap
            return days_on_hand
        else:
            # If no sales activity, return a high value to indicate no immediate need
            return 999
        
    def update_pricing_display(self):
        """Update the pricing results treeview with additional metrics"""
        # Clear existing items
        for item in self.pricing_tree.get_children():
            self.pricing_tree.delete(item)
        
        # Add new results
        for rec in self.pricing_recommendations:
            price_change_pct = ((rec.recommended_price - rec.current_price) / rec.current_price * 100) if rec.current_price > 0 else 0
            
            # Get additional metrics from inventory data if available
            sales_volume = 0
            revenue = 0
            
            if self.inventory_data is not None:
                item_match = self.inventory_data[self.inventory_data['full_name'] == rec.item_name]
                if not item_match.empty:
                    inventory_item = item_match.iloc[0]
                    # Get sales volume and revenue from sales data if available
                    if self.sales_data is not None:
                        # Try to find sales data for this item
                        item_column = None
                        for col in ['ItemRefFullName', 'SalesReceiptLineItemRefFullName', 'InvoiceLineItemRefFullName']:
                            if col in self.sales_data.columns:
                                item_column = col
                                break
                        
                        if item_column:
                            item_sales = self.sales_data[self.sales_data[item_column] == rec.item_name]
                            sales_volume = len(item_sales)
                            if 'SalesReceiptLineAmount' in item_sales.columns:
                                revenue = item_sales['SalesReceiptLineAmount'].sum()
            
            self.pricing_tree.insert('', 'end', values=(
                rec.item_name,  # Item
                rec.tier,  # ABC
                f"${rec.current_price:.2f}",  # Current Price
                f"${rec.cost:.2f}",  # Cost
                f"${rec.recommended_price:.2f}",  # Recommended
                f"{price_change_pct:+.1f}%",  # Change %
                f"{rec.margin_percentage*100:.1f}%",  # Margin %
                f"{sales_volume:.0f}",  # Sales Volume
                f"${revenue:.2f}",  # Revenue
                f"{rec.confidence*100:.0f}%",  # Confidence
                rec.reasoning[:50] + "..." if len(rec.reasoning) > 50 else rec.reasoning  # Reasoning
            ))
        
    def update_charts(self):
        """Update the analytics charts"""
        # Clear previous charts
        for ax in [self.ax1, self.ax2, self.ax3, self.ax4]:
            ax.clear()
        
        try:
            if self.forecast_results and len(self.forecast_results) > 0:
                # Chart 1: ABC Distribution
                abc_counts = {}
                for result in self.forecast_results:
                    if hasattr(result, 'abc_class'):
                        abc_counts[result.abc_class] = abc_counts.get(result.abc_class, 0) + 1
                
                if abc_counts:
                    self.ax1.pie(abc_counts.values(), labels=abc_counts.keys(), autopct='%1.1f%%')
                    self.ax1.set_title('ABC Distribution')
                else:
                    self.ax1.text(0.5, 0.5, 'No ABC data available', ha='center', va='center')
                    self.ax1.set_title('ABC Distribution')
            
            if self.pricing_recommendations and len(self.pricing_recommendations) > 0:
                # Chart 2: Price Changes
                price_changes = [(r.recommended_price - r.current_price) / r.current_price * 100 
                               for r in self.pricing_recommendations if r.current_price > 0]
                
                if price_changes:
                    self.ax2.hist(price_changes, bins=min(20, len(price_changes)), alpha=0.7)
                    self.ax2.set_xlabel('Price Change (%)')
                    self.ax2.set_ylabel('Number of Items')
                    self.ax2.set_title('Price Change Distribution')
                else:
                    self.ax2.text(0.5, 0.5, 'No price data available', ha='center', va='center')
                    self.ax2.set_title('Price Change Distribution')
                
                # Chart 3: Margins by ABC Class
                margins_by_class = {}
                for rec in self.pricing_recommendations:
                    if hasattr(rec, 'tier') and hasattr(rec, 'margin_percentage'):
                        if rec.tier not in margins_by_class:
                            margins_by_class[rec.tier] = []
                        margins_by_class[rec.tier].append(rec.margin_percentage * 100)
                
                if margins_by_class:
                    for abc_class, margins in margins_by_class.items():
                        self.ax3.boxplot(margins, labels=[abc_class])
                    self.ax3.set_ylabel('Margin (%)')
                    self.ax3.set_title('Margins by ABC Class')
                else:
                    self.ax3.text(0.5, 0.5, 'No margin data available', ha='center', va='center')
                    self.ax3.set_title('Margins by ABC Class')
            
            # Chart 4: Top Items by Value
            if self.forecast_results and len(self.forecast_results) > 0:
                try:
                    top_items = sorted(self.forecast_results, key=lambda x: getattr(x, 'total_value', 0), reverse=True)[:10]
                    if top_items:
                        item_names = [getattr(r, 'item_name', f'Item {i}') for i, r in enumerate(top_items)]
                        values = [getattr(r, 'total_value', 0) for r in top_items]
                        
                        if values and any(v > 0 for v in values):
                            self.ax4.barh(range(len(item_names)), values)
                            self.ax4.set_yticks(range(len(item_names)))
                            self.ax4.set_yticklabels(item_names)
                            self.ax4.set_xlabel('Total Value ($)')
                            self.ax4.set_title('Top 10 Items by Value')
                        else:
                            self.ax4.text(0.5, 0.5, 'No value data available', ha='center', va='center')
                            self.ax4.set_title('Top 10 Items by Value')
                    else:
                        self.ax4.text(0.5, 0.5, 'No forecast results available', ha='center', va='center')
                        self.ax4.set_title('Top 10 Items by Value')
                except Exception as e:
                    self.ax4.text(0.5, 0.5, f'Error: {str(e)}', ha='center', va='center')
                    self.ax4.set_title('Top 10 Items by Value')
            else:
                self.ax4.text(0.5, 0.5, 'No forecast data available', ha='center', va='center')
                self.ax4.set_title('Top 10 Items by Value')
        
        except Exception as e:
            # If any chart creation fails, show error message
            for ax in [self.ax1, self.ax2, self.ax3, self.ax4]:
                ax.clear()
                ax.text(0.5, 0.5, f'Chart Error: {str(e)}', ha='center', va='center')
        
        # Adjust layout
        try:
            self.fig.tight_layout()
            self.canvas.draw()
        except Exception as e:
            print(f"Error updating charts: {e}")
        
    def export_forecast(self):
        """Export forecast results"""
        if not self.forecast_results:
            messagebox.showwarning("Warning", "No forecast results to export")
            return
        
        filename = filedialog.asksaveasfilename(
            title="Save Forecast Results",
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                self.forecast_engine.export_results(self.forecast_results, filename)
                messagebox.showinfo("Success", f"Forecast results exported to {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Error exporting results: {str(e)}")
    
    def export_pricing(self):
        """Export pricing recommendations"""
        if not self.pricing_recommendations:
            messagebox.showwarning("Warning", "No pricing recommendations to export")
            return
        
        filename = filedialog.asksaveasfilename(
            title="Save Pricing Report",
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                self.pricing_analyzer.export_pricing_report(self.pricing_recommendations, filename)
                messagebox.showinfo("Success", f"Pricing report exported to {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Error exporting pricing report: {str(e)}")
    
    def generate_advanced_analytics(self):
        """Generate advanced analytics in a separate thread"""
        def analytics_thread():
            try:
                # Use thread-safe GUI updates
                self.root.after(0, lambda: self.analytics_status_var.set("Generating advanced analytics..."))
                self.root.after(0, lambda: self.generate_analytics_btn.config(state="disabled"))
                self.root.after(0, self.root.update)
                
                if self.sales_data is None or self.inventory_data is None:
                    messagebox.showerror("Error", "Please load data first")
                    return
                
                # Convert inventory DataFrame to dictionary format expected by analytics
                inventory_dict = {}
                for _, row in self.inventory_data.iterrows():
                    item_name = row.get('full_name', row.get('sku', ''))
                    if item_name:
                        inventory_dict[item_name] = {
                            'qty_on_hand': row.get('qty_on_hand', 0),
                            'purchase_cost': row.get('purchase_cost', 0),
                            'vendor': row.get('vendor', 'Unknown'),
                            'average_cost': row.get('average_cost', 0)
                        }
                
                print(f"DEBUG: Converted {len(inventory_dict)} inventory items to dictionary")
                print(f"DEBUG: Sales data columns: {list(self.sales_data.columns)}")
                print(f"DEBUG: Sample inventory items: {list(inventory_dict.keys())[:5]}")
                
                # Generate ABC classification if not available
                abc_classification = {}
                if hasattr(self, 'forecast_results') and self.forecast_results:
                    for result in self.forecast_results:
                        if hasattr(result, 'item_name') and hasattr(result, 'abc_class'):
                            abc_classification[result.item_name] = result.abc_class
                
                # Generate analytics report
                self.analytics_results = self.advanced_analytics.generate_analytics_report(
                    self.sales_data, 
                    inventory_dict, 
                    abc_classification,
                    {}  # Empty forecast results for now
                )
                
                # Update displays with thread safety
                self.root.after(0, self.update_analytics_displays)
                
                # Enable export button with thread safety
                self.root.after(0, lambda: self.export_analytics_btn.config(state="normal"))
                self.root.after(0, lambda: self.analytics_status_var.set("Analytics generated successfully"))
                
            except Exception as e:
                self.root.after(0, lambda: self.analytics_status_var.set(f"Error: {str(e)}"))
                self.root.after(0, lambda: messagebox.showerror("Error", f"Failed to generate analytics: {e}"))
            finally:
                self.root.after(0, lambda: self.generate_analytics_btn.config(state="normal"))
        
        threading.Thread(target=analytics_thread, daemon=True).start()
    
    def update_analytics_displays(self):
        """Update all analytics displays with results"""
        if not self.analytics_results:
            return
        
        try:
            # Add debug prints to understand the data structure
            print(f"DEBUG: Analytics results keys: {list(self.analytics_results.keys())}")
            print(f"DEBUG: Turnover metrics count: {len(self.analytics_results.get('turnover_metrics', []))}")
            print(f"DEBUG: Carrying costs count: {len(self.analytics_results.get('carrying_costs', []))}")
            print(f"DEBUG: Supplier metrics count: {len(self.analytics_results.get('supplier_metrics', []))}")
            print(f"DEBUG: Demand variability count: {len(self.analytics_results.get('demand_variability', []))}")
            
            # Update summary
            summary = self.analytics_results['summary']
            summary_text = f"""
ADVANCED ANALYTICS SUMMARY
==========================

Total Items Analyzed: {summary['total_items_analyzed']}
Average Turnover Rate: {summary['avg_turnover_rate']:.2f}
Average Carrying Cost %: {summary['avg_carrying_cost_percentage']:.1f}%
Total Suppliers: {summary['total_suppliers']}
Average Supplier Performance: {summary['avg_supplier_performance']:.1%}
High Variability Items: {summary['high_variability_items']}

KEY INSIGHTS:
- Inventory turnover analysis completed for all items
- Carrying costs calculated including storage, insurance, and obsolescence
- Supplier performance metrics evaluated
- Demand variability assessed for forecasting accuracy
            """
            
            self.summary_text.delete(1.0, tk.END)
            self.summary_text.insert(1.0, summary_text)
        
            # Update turnover tree
            for item in self.turnover_tree.get_children():
                self.turnover_tree.delete(item)
            
            for metric in self.analytics_results['turnover_metrics']:
                # Get quantity on hand from inventory data
                qty_on_hand = 0
                if hasattr(self, 'inventory_data') and self.inventory_data is not None:
                    # Find the item in inventory data
                    for item_name, item_data in self.inventory_data.items():
                        if item_name == metric.item_name:
                            qty_on_hand = item_data.get('qty_on_hand', 0)
                            break
                
                self.turnover_tree.insert('', 'end', values=(
                    metric.item_name,
                    f"{metric.turnover_rate:.2f}",
                    f"{metric.days_inventory:.0f}",
                    f"{qty_on_hand:.0f}",
                    metric.performance_rating,
                    metric.abc_class
                ))
            
            # Update carrying costs tree
            for item in self.carrying_costs_tree.get_children():
                self.carrying_costs_tree.delete(item)
            
            for cost in self.analytics_results['carrying_costs']:
                self.carrying_costs_tree.insert('', 'end', values=(
                    cost.item_name,
                    f"${cost.avg_inventory_value:.2f}",
                    f"${cost.annual_carrying_cost:.2f}",
                    f"{cost.total_cost_percentage:.1f}%",
                    f"{cost.qty_on_hand:.0f}",
                    "High" if cost.total_cost_percentage > 20 else "Medium" if cost.total_cost_percentage > 10 else "Low"
                ))
            
            # Update supplier performance tree
            for item in self.supplier_tree.get_children():
                self.supplier_tree.delete(item)
            
            for supplier in self.analytics_results['supplier_metrics']:
                self.supplier_tree.insert('', 'end', values=(
                    supplier.supplier_name,
                    supplier.total_items,
                    f"{supplier.performance_score:.1%}",
                    supplier.risk_level,
                    f"${supplier.total_spend:.2f}"
                ))
            
            # Update demand variability tree
            for item in self.demand_variability_tree.get_children():
                self.demand_variability_tree.delete(item)
            
            for variability in self.analytics_results['demand_variability']:
                self.demand_variability_tree.insert('', 'end', values=(
                    variability.item_name,
                    variability.variability_rating,
                    f"{variability.coefficient_of_variation:.2f}",
                    f"{variability.seasonality_strength:.1%}",
                    f"{variability.trend_strength:.1%}"
                ))
            
            # Update all individual charts
            self.update_turnover_chart()
            self.update_carrying_costs_chart()
            self.update_supplier_performance_chart()
            self.update_demand_variability_chart()
                
        except Exception as e:
            print(f"Error updating analytics displays: {e}")
            import traceback
            print(f"Full traceback: {traceback.format_exc()}")
    
    def export_analytics_report(self):
        """Export analytics results to Excel"""
        if not self.analytics_results:
            messagebox.showwarning("Warning", "No analytics results to export")
            return
        
        filename = filedialog.asksaveasfilename(
            title="Save Analytics Report",
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                self.advanced_analytics.export_analytics_to_excel(self.analytics_results, filename)
                messagebox.showinfo("Success", f"Analytics report exported to {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export analytics report: {e}")
    
    def update_analytics_charts(self):
        """Update the analytics charts"""
        # Clear previous charts
        for ax in [self.ax1, self.ax2, self.ax3, self.ax4]:
            ax.clear()
        
        try:
            if self.analytics_results:
                # Chart 1: Turnover Performance Distribution
                if self.analytics_results['turnover_metrics']:
                    performance_counts = {}
                    for metric in self.analytics_results['turnover_metrics']:
                        performance_counts[metric.performance_rating] = performance_counts.get(metric.performance_rating, 0) + 1
                    
                    if performance_counts:
                        self.ax1.pie(performance_counts.values(), labels=performance_counts.keys(), autopct='%1.1f%%')
                        self.ax1.set_title('Turnover Performance Distribution')
                
                # Chart 2: Carrying Costs Distribution
                if self.analytics_results['carrying_costs']:
                    cost_percentages = [cost.total_cost_percentage for cost in self.analytics_results['carrying_costs']]
                    if cost_percentages:
                        self.ax2.hist(cost_percentages, bins=20, alpha=0.7, edgecolor='black')
                        self.ax2.set_title('Carrying Costs Distribution')
                        self.ax2.set_xlabel('Cost Percentage')
                        self.ax2.set_ylabel('Number of Items')
                
                # Chart 3: Supplier Performance
                if self.analytics_results['supplier_metrics']:
                    suppliers = [s.supplier_name for s in self.analytics_results['supplier_metrics']]
                    scores = [s.performance_score for s in self.analytics_results['supplier_metrics']]
                    if suppliers and scores:
                        self.ax3.bar(suppliers, scores)
                        self.ax3.set_title('Supplier Performance Scores')
                        self.ax3.set_ylabel('Performance Score')
                        plt.setp(self.ax3.xaxis.get_majorticklabels(), rotation=45, ha='right')
                
                # Chart 4: Demand Variability
                if self.analytics_results['demand_variability']:
                    variability_ratings = [v.variability_rating for v in self.analytics_results['demand_variability']]
                    rating_counts = {}
                    for rating in variability_ratings:
                        rating_counts[rating] = rating_counts.get(rating, 0) + 1
                    
                    if rating_counts:
                        self.ax4.bar(rating_counts.keys(), rating_counts.values())
                        self.ax4.set_title('Demand Variability Distribution')
                        self.ax4.set_ylabel('Number of Items')
            
            # Refresh canvas
            self.analytics_canvas.draw()
            
        except Exception as e:
            print(f"Error updating analytics charts: {e}")
    
    def update_turnover_chart(self):
        """Update turnover performance chart with clickable functionality"""
        try:
            self.turnover_ax.clear()
            
            if self.analytics_results and self.analytics_results.get('turnover_metrics'):
                performance_counts = {}
                for metric in self.analytics_results['turnover_metrics']:
                    performance_counts[metric.performance_rating] = performance_counts.get(metric.performance_rating, 0) + 1
                
                if performance_counts:
                    wedges, texts, autotexts = self.turnover_ax.pie(performance_counts.values(), labels=performance_counts.keys(), autopct='%1.1f%%')
                    self.turnover_ax.set_title('Turnover Performance Distribution (Click to see items)')
                    
                    # Store data for click handling
                    self.turnover_wedges = wedges
                    self.turnover_performance_data = performance_counts
                    self.turnover_metrics = self.analytics_results['turnover_metrics']
                    
                    # Connect click event
                    self.turnover_canvas.mpl_connect('button_press_event', self.on_turnover_chart_click)
            
            self.turnover_canvas.draw()
        except Exception as e:
            print(f"Error updating turnover chart: {e}")
    
    def on_turnover_chart_click(self, event):
        """Handle clicks on turnover chart"""
        if event.inaxes == self.turnover_ax and hasattr(self, 'turnover_wedges'):
            # Find which wedge was clicked
            for i, wedge in enumerate(self.turnover_wedges):
                if wedge.contains(event)[0]:
                    performance_rating = list(self.turnover_performance_data.keys())[i]
                    self.show_turnover_items(performance_rating)
                    break
    
    def show_turnover_items(self, performance_rating):
        """Show items for a specific turnover performance rating"""
        if not hasattr(self, 'turnover_metrics'):
            return
        
        # Filter items by performance rating
        filtered_items = [metric for metric in self.turnover_metrics if metric.performance_rating == performance_rating]
        
        if not filtered_items:
            messagebox.showinfo("No Items", f"No items found for {performance_rating} performance rating")
            return
        
        # Create a new window to show the items
        dialog = tk.Toplevel(self.root)
        dialog.title(f"Items with {performance_rating} Turnover Performance")
        dialog.geometry("600x400")
        
        # Create treeview
        columns = ('Item Name', 'Turnover Rate', 'Days Inventory', 'Qty on Hand', 'ABC Class')
        tree = ttk.Treeview(dialog, columns=columns, show='headings', height=15)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)
        
        # Add items
        for item in filtered_items:
            tree.insert('', 'end', values=(
                item.item_name,
                f"{item.turnover_rate:.2f}",
                f"{item.days_inventory:.0f}",
                f"{getattr(item, 'qty_on_hand', 0):.0f}",
                item.abc_class
            ))
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(dialog, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        dialog.columnconfigure(0, weight=1)
        dialog.rowconfigure(0, weight=1)
    
    def update_carrying_costs_chart(self):
        """Update carrying costs chart"""
        try:
            self.carrying_ax.clear()
            
            if self.analytics_results and self.analytics_results.get('carrying_costs'):
                cost_percentages = [cost.total_cost_percentage for cost in self.analytics_results['carrying_costs']]
                if cost_percentages:
                    self.carrying_ax.hist(cost_percentages, bins=20, alpha=0.7, edgecolor='black')
                    self.carrying_ax.set_title('Carrying Costs Distribution')
                    self.carrying_ax.set_xlabel('Cost Percentage')
                    self.carrying_ax.set_ylabel('Number of Items')
            
            self.carrying_canvas.draw()
        except Exception as e:
            print(f"Error updating carrying costs chart: {e}")
    
    def update_supplier_performance_chart(self):
        """Update supplier performance chart"""
        try:
            self.supplier_ax.clear()
            
            if self.analytics_results and self.analytics_results.get('supplier_metrics'):
                suppliers = [s.supplier_name for s in self.analytics_results['supplier_metrics']]
                scores = [s.performance_score for s in self.analytics_results['supplier_metrics']]
                if suppliers and scores:
                    self.supplier_ax.bar(suppliers, scores)
                    self.supplier_ax.set_title('Supplier Performance Scores')
                    self.supplier_ax.set_ylabel('Performance Score')
                    plt.setp(self.supplier_ax.xaxis.get_majorticklabels(), rotation=45, ha='right')
            
            self.supplier_canvas.draw()
        except Exception as e:
            print(f"Error updating supplier performance chart: {e}")
    
    def update_demand_variability_chart(self):
        """Update demand variability chart"""
        try:
            self.demand_ax.clear()
            
            if self.analytics_results and self.analytics_results.get('demand_variability'):
                variability_ratings = [v.variability_rating for v in self.analytics_results['demand_variability']]
                rating_counts = {}
                for rating in variability_ratings:
                    rating_counts[rating] = rating_counts.get(rating, 0) + 1
                
                if rating_counts:
                    self.demand_ax.bar(rating_counts.keys(), rating_counts.values())
                    self.demand_ax.set_title('Demand Variability Distribution')
                    self.demand_ax.set_ylabel('Number of Items')
            
            self.demand_canvas.draw()
        except Exception as e:
            print(f"Error updating demand variability chart: {e}")
    
    def load_vendor_cache(self):
        """Load vendor forecast cache"""
        try:
            if self.cache_file.exists():
                with open(self.cache_file, 'r') as f:
                    self.vendor_forecast_cache = json.load(f)
                print(f"DEBUG: Loaded vendor cache from {self.cache_file}")
                print(f"DEBUG: Cache contains vendors: {list(self.vendor_forecast_cache.keys())}")
            else:
                self.vendor_forecast_cache = {}
                print(f"DEBUG: No cache file found at {self.cache_file}")
        except Exception as e:
            print(f"Error loading vendor forecast cache: {e}")
    
    def save_vendor_cache(self):
        """Save vendor forecast cache"""
        try:
            with open(self.cache_file, 'w') as f:
                json.dump(self.vendor_forecast_cache, f)
            print(f"DEBUG: Saved vendor cache to {self.cache_file}")
            print(f"DEBUG: Cache contains vendors: {list(self.vendor_forecast_cache.keys())}")
        except Exception as e:
            print(f"Error saving vendor forecast cache: {e}")
    
    def load_exclusions(self):
        """Load persisted excluded items per vendor for both tabs"""
        try:
            if self.exclusions_file.exists():
                with open(self.exclusions_file, 'r') as f:
                    data = json.load(f)
                self.excluded_forecast_by_vendor = data.get('forecast', {})
                self.excluded_po_by_vendor = data.get('po', {})
            else:
                self.excluded_forecast_by_vendor = {}
                self.excluded_po_by_vendor = {}
        except Exception as e:
            print(f"Error loading exclusions: {e}")
            self.excluded_forecast_by_vendor = {}
            self.excluded_po_by_vendor = {}
    
    def save_exclusions(self):
        """Persist excluded items per vendor for both tabs"""
        try:
            data = {
                'forecast': self.excluded_forecast_by_vendor,
                'po': self.excluded_po_by_vendor
            }
            with open(self.exclusions_file, 'w') as f:
                json.dump(data, f)
        except Exception as e:
            print(f"Error saving exclusions: {e}")
    
    def get_cached_forecast(self, vendor):
        """Get cached forecast for a vendor"""
        return self.vendor_forecast_cache.get(vendor, None)
    
    def cache_forecast(self, vendor, forecast_results):
        """Cache forecast results for a vendor"""
        try:
            # Convert forecast results to serializable format
            serializable_results = []
            for result in forecast_results:
                serializable_result = {
                    'item_name': result.item_name,
                    'forecast_periods': result.forecast_periods,
                    'quantities': result.quantities,
                    'amounts': result.amounts,
                    'confidence': result.confidence,
                    'method': result.method.value if hasattr(result.method, 'value') else str(result.method),
                    'abc_class': result.abc_class,
                    'total_value': result.total_value,
                    'trend_direction': result.trend_direction
                }
                serializable_results.append(serializable_result)
            
            self.vendor_forecast_cache[vendor] = serializable_results
            self.save_vendor_cache()
            print(f"Cached forecast for vendor: {vendor} ({len(serializable_results)} items)")
        except Exception as e:
            print(f"Error caching forecast for vendor {vendor}: {e}")
    
    def clear_vendor_cache(self):
        """Clear all vendor forecast cache"""
        try:
            self.vendor_forecast_cache = {}
            if self.cache_file.exists():
                self.cache_file.unlink()
            
            # Clear current forecast display
            self.forecast_results = []
            self.update_forecast_display()
            
            messagebox.showinfo("Cache Cleared", "Vendor forecast cache has been cleared successfully.")
            print("Vendor forecast cache cleared")
        except Exception as e:
            messagebox.showerror("Error", f"Error clearing cache: {str(e)}")
            print(f"Error clearing vendor forecast cache: {e}")
    
    def on_vendor_selection_change(self, event=None):
        """Handle vendor selection change"""
        selected_vendor = self.vendor_var.get()
        print(f"DEBUG: Vendor selection changed to: {selected_vendor}")
        if selected_vendor and selected_vendor != "All":
            print(f"DEBUG: Attempting to load cached forecast for vendor: {selected_vendor}")
            self.load_cached_forecast_for_vendor(selected_vendor)
        # Load persisted exclusions for this vendor into the live set
        self.excluded_items_forecast = set(self.excluded_forecast_by_vendor.get(selected_vendor, []))
        self.update_forecast_display()
    
    def load_cached_forecast_for_vendor(self, vendor):
        """Load cached forecast for a specific vendor"""
        print(f"DEBUG: Checking cache for vendor: {vendor}")
        print(f"DEBUG: Available cached vendors: {list(self.vendor_forecast_cache.keys())}")
        cached_results = self.get_cached_forecast(vendor)
        if cached_results:
            print(f"DEBUG: Found cached results for {vendor}: {len(cached_results)} items")
            # Convert back to ForecastResult objects
            self.forecast_results = []
            for cached_result in cached_results:
                # Recreate ForecastResult object with all required fields
                result = type('ForecastResult', (), {
                    'item_name': cached_result['item_name'],
                    'forecast_periods': cached_result['forecast_periods'],
                    'quantities': cached_result['quantities'],
                    'amounts': cached_result['amounts'],
                    'confidence': cached_result['confidence'],
                    'method': cached_result['method'],
                    'abc_class': cached_result['abc_class'],
                    'total_value': cached_result['total_value'],
                    'trend_direction': cached_result['trend_direction']
                })()
                self.forecast_results.append(result)
            
            # Update display
            self.update_forecast_display()
            print(f"Loaded cached forecast for vendor: {vendor} ({len(self.forecast_results)} items)")
        else:
            # Clear display if no cached forecast
            self.forecast_results = []
            self.update_forecast_display()
            print(f"No cached forecast found for vendor: {vendor}")
    
    def force_refresh_data(self):
        """Force refresh all data by clearing caches and reloading from Excel"""
        def force_refresh_thread():
            try:
                self.data_status_var.set("Force refreshing data...")
                self.root.update()
                
                filename = self.file_var.get()
                if not filename or not os.path.exists(filename):
                    messagebox.showerror("Error", "Please select a valid Excel file")
                    return
                
                # Clear all cache files
                cache_dir = Path("cache")
                if cache_dir.exists():
                    for cache_file in cache_dir.glob("*.pkl"):
                        try:
                            cache_file.unlink()
                            print(f"Deleted cache file: {cache_file}")
                        except Exception as e:
                            print(f"Error deleting {cache_file}: {e}")
                
                # Clear database if it exists
                if self.data_manager.db_path.exists():
                    try:
                        self.data_manager.db_path.unlink()
                        print(f"Deleted database: {self.data_manager.db_path}")
                    except Exception as e:
                        print(f"Error deleting database: {e}")
                
                # Clear vendor forecast cache
                vendor_cache_file = Path("vendor_forecast_cache.json")
                if vendor_cache_file.exists():
                    try:
                        vendor_cache_file.unlink()
                        print(f"Deleted vendor cache: {vendor_cache_file}")
                    except Exception as e:
                        print(f"Error deleting vendor cache: {e}")
                
                self.data_status_var.set("Caches cleared. Loading fresh data...")
                self.root.update()
                
                # Force reload data from Excel
                if self.use_database_var.get():
                    # Create new database
                    self.data_manager.create_database(filename)
                    self.data_status_var.set("Database recreated with fresh data")
                else:
                    # Load directly from Excel
                    if self.load_all_data_var.get():
                        self.sales_data = self.data_manager.load_all_sales_data(filename)
                    else:
                        self.sales_data = self.data_manager.load_sales_data_efficient(filename, max_rows=10000000)  # Load all data
                    inventory_dict = self.data_manager.load_inventory_data_efficient(filename)
                    
                    # Convert inventory to DataFrame
                    if inventory_dict:
                        self.inventory_data = pd.DataFrame.from_dict(inventory_dict, orient='index')
                        self.inventory_data.reset_index(inplace=True)
                        self.inventory_data.rename(columns={'index': 'full_name'}, inplace=True)
                    else:
                        self.inventory_data = pd.DataFrame()
                    
                    self.data_status_var.set(f"Excel loaded: {len(self.sales_data)} sales records, {len(self.inventory_data)} items")
                
                # Get available vendors and update dropdown
                vendors = self.data_manager.get_available_vendors(filename)
                
                # Update vendor combo with available vendors
                if hasattr(self, 'vendor_combo') and self.vendor_combo:
                    self.vendor_combo['values'] = ["All"] + list(vendors)
                    self.vendor_combo.set("All")  # Reset to "All"
                
                # Update purchase orders vendor combo with available vendors
                if hasattr(self, 'po_vendor_combo') and self.po_vendor_combo:
                    self.po_vendor_combo['values'] = ["All"] + list(vendors)
                    self.po_vendor_combo.set("All")  # Reset to "All"
                
                # Update supplier performance vendor combo if it exists
                if hasattr(self, 'supplier_vendor_combo') and self.supplier_vendor_combo:
                    self.supplier_vendor_combo['values'] = ["All"] + list(vendors)
                    self.supplier_vendor_combo.set("All")  # Reset to "All"
                
                # Update database stats
                if self.use_database_var.get():
                    stats = self.data_manager.get_database_stats()
                    if stats['sales_date_range'][0] and stats['sales_date_range'][1]:
                        date_range = f"{stats['sales_date_range'][0]} to {stats['sales_date_range'][1]}"
                    else:
                        date_range = "No date range"
                    
                    self.db_stats_var.set(f"Date Range: {date_range} | Active Items: {stats['active_items']}")
                
                # Initialize dashboard
                self._initialize_dashboard()
                
                # Save current state
                self.last_loaded_file = filename
                self.last_use_database = self.use_database_var.get()
                self.last_incremental_update = self.incremental_update_var.get()
                self.last_load_all_data = self.load_all_data_var.get()
                self.save_state()
                
                # Clear auto-load status
                self.auto_load_status_var.set("")
                
                self.data_status_var.set("Force refresh complete!")
                
            except Exception as e:
                self.data_status_var.set("Error during force refresh")
                messagebox.showerror("Error", f"Error during force refresh: {str(e)}")
        
        threading.Thread(target=force_refresh_thread, daemon=True).start()
    
    def generate_po_forecast(self):
        """Generate vendor-specific forecast for purchase orders"""
        def po_forecast_thread():
            try:
                # Reset progress
                self.po_progress_var.set(0)
                self.po_progress_label.config(text="Starting vendor forecast generation...")
                self.root.update_idletasks()
                
                filename = self.file_var.get()
                if not filename or not os.path.exists(filename):
                    messagebox.showerror("Error", "Please select a valid Excel file")
                    return
                
                # Check if vendor is selected
                selected_vendor = self.po_vendor_var.get()
                if selected_vendor == "All":
                    messagebox.showwarning("Warning", "Please select a specific vendor for purchase order generation")
                    return
                
                # Update engine parameters
                self.forecast_engine.forecast_period = int(self.po_period_var.get())
                self.forecast_engine.alpha = 0.3
                
                # Load vendor-specific data
                if self.sales_data is None or self.inventory_data is None:
                    if self.use_database_var.get() and self.data_manager.db_path.exists():
                        self.sales_data = self.data_manager.get_sales_data_from_db(vendor=selected_vendor)
                        inventory_dict = self.data_manager.get_inventory_data_from_db(vendor=selected_vendor)
                        
                        # Convert dictionary to DataFrame safely
                        if isinstance(inventory_dict, dict) and inventory_dict:
                            self.inventory_data = pd.DataFrame.from_dict(inventory_dict, orient='index')
                            self.inventory_data.reset_index(inplace=True)
                            self.inventory_data.rename(columns={'index': 'full_name'}, inplace=True)
                        else:
                            # Create a minimal DataFrame if no inventory data
                            self.inventory_data = pd.DataFrame({'full_name': [], 'sku': []})
                    else:
                        # Fall back to Excel loading
                        if self.load_all_data_var.get():
                            self.sales_data = self.data_manager.load_sales_data_by_vendor(filename, selected_vendor, max_rows=1000000)
                        else:
                            self.sales_data = self.data_manager.load_sales_data_by_vendor(filename, selected_vendor, max_rows=100000)
                        inventory_dict = self.data_manager.load_inventory_data_by_vendor(filename, selected_vendor)
                        
                        # Convert dictionary to DataFrame safely
                        if isinstance(inventory_dict, dict) and inventory_dict:
                            self.inventory_data = pd.DataFrame.from_dict(inventory_dict, orient='index')
                            self.inventory_data.reset_index(inplace=True)
                            self.inventory_data.rename(columns={'index': 'full_name'}, inplace=True)
                        else:
                            # Create a minimal DataFrame if no inventory data
                            self.inventory_data = pd.DataFrame({'full_name': [], 'sku': []})
                
                if len(self.sales_data) == 0:
                    messagebox.showwarning("Warning", f"No sales data found for vendor: {selected_vendor}")
                    return
                
                # Filter inventory data for vendor-specific forecast
                vendor_inventory = self.inventory_data[self.inventory_data['vendor'] == selected_vendor].copy()
                if len(vendor_inventory) == 0:
                    messagebox.showwarning("Warning", f"No inventory data found for vendor: {selected_vendor}")
                    return
                
                print(f"Debug: Generating PO forecast for {selected_vendor}: {len(vendor_inventory)} items")
                
                # Generate forecast
                # Map method string to ForecastMethod enum
                method_map = {
                    "weighted_average": ForecastMethod.WEIGHTED_AVERAGE,
                    "exponential_smoothing": ForecastMethod.EXPONENTIAL_SMOOTHING,
                    "linear": ForecastMethod.LINEAR,
                    "moving_average": ForecastMethod.MOVING_AVERAGE,
                    "seasonal": ForecastMethod.SEASONAL,
                    "random_forest": ForecastMethod.RANDOM_FOREST,
                    "exponential": ForecastMethod.EXPONENTIAL,
                    "all": ForecastMethod.ALL
                }
                method = method_map.get(self.po_method_var.get(), ForecastMethod.WEIGHTED_AVERAGE)
                
                # Progress callback function with thread safety
                def update_progress(progress):
                    try:
                        # Use after() to schedule GUI updates on the main thread
                        self.root.after(0, lambda: self.po_progress_var.set(progress))
                        self.root.after(0, lambda: self.po_progress_label.config(text=f"Processing {selected_vendor}: {progress:.1f}%"))
                        self.root.after(0, self.root.update_idletasks)
                    except Exception as e:
                        # Silently ignore widget errors to prevent crashes
                        pass
                
                po_forecast_results = self.forecast_engine.generate_forecast(
                    sales_data=self.sales_data,
                    items=vendor_inventory,
                    method=method,
                    progress_callback=update_progress
                )
                
                print(f"Debug: PO forecast results count: {len(po_forecast_results)}")
                
                # Store PO forecast results separately
                self.po_forecast_results = po_forecast_results
                
                # Cache the forecast results for this vendor
                self.cache_forecast(selected_vendor, po_forecast_results)
                
                # Update results display
                self.update_po_forecast_display()
                
                # Update progress to completion
                self.po_progress_var.set(100)
                self.po_progress_label.config(text=f"PO forecast completed: {len(po_forecast_results)} items for {selected_vendor}")
                self.root.update_idletasks()
                
                messagebox.showinfo("Success", f"Purchase order forecast completed: {len(po_forecast_results)} items for {selected_vendor}")
                
            except Exception as e:
                import traceback
                error_details = f"Error generating PO forecast: {str(e)}\n\nFull traceback:\n{traceback.format_exc()}"
                print(f"DEBUG: {error_details}")  # Print to console for debugging
                messagebox.showerror("Error", f"Error generating PO forecast: {str(e)}")
        
        threading.Thread(target=po_forecast_thread, daemon=True).start()
    
    def update_po_forecast_display(self):
        """Update the purchase order forecast display"""
        try:
            # Clear existing items
            for item in self.po_forecast_tree.get_children():
                self.po_forecast_tree.delete(item)
            
            if not hasattr(self, 'po_forecast_results') or not self.po_forecast_results:
                return
            
            # Process forecast results
            total_cost = 0
            abc_counts = {'A': 0, 'B': 0, 'C': 0}
            high_priority_count = 0
            total_confidence = 0
            
            for result in self.po_forecast_results:
                # Get inventory item
                inventory_item = None
                if hasattr(self, 'inventory_data') and self.inventory_data is not None:
                    # Find matching inventory item
                    matching_items = self.inventory_data[self.inventory_data['full_name'] == result.item_name]
                    if not matching_items.empty:
                        inventory_item = matching_items.iloc[0].to_dict()
                
                # Extract values with defaults
                item_name = result.item_name if result.item_name else "Unknown"
                description = inventory_item.get('purchase_desc', '') if inventory_item else ''
                abc_class = result.abc_class if result.abc_class else 'C'
                purchase_price = inventory_item.get('purchase_cost', 0) if inventory_item else 0
                qty_on_hand = inventory_item.get('qty_on_hand', 0) if inventory_item else 0
                qty_on_order = inventory_item.get('qty_on_order', 0) if inventory_item else 0
                qty_on_sales_order = inventory_item.get('qty_on_sales_order', 0) if inventory_item else 0
                reorder_point = inventory_item.get('reorder_point', 0) if inventory_item else 0
                min_lot = inventory_item.get('min_lot', 1) if inventory_item else 1
                round_to = inventory_item.get('round_to', 1) if inventory_item else 1
                
                # Calculate metrics (stockout-adjusted)
                avg_daily_sales = self._calculate_avg_daily_sales(item_name, inventory_item)
                days_on_hand = self._calculate_days_on_hand(inventory_item, avg_daily_sales) if inventory_item else 0
                total_available = qty_on_hand + qty_on_order - qty_on_sales_order
                days_until_stockout = (total_available / avg_daily_sales) if avg_daily_sales > 0 else 999
                
                # Determine active/special flags
                is_active = bool(inventory_item.get('is_active', True)) if inventory_item is not None else True
                desc_lc = str(inventory_item.get('purchase_desc', '')).lower() if inventory_item is not None else ''
                is_special = 'special' in desc_lc

                # Calculate suggested quantity based on expected sales over PO period
                expected_sales_period = max(0, avg_daily_sales * int(self.po_period_var.get()))
                expected_sales_for_calc = 0 if (not is_active or is_special) else expected_sales_period
                suggested_qty = self._calculate_suggested_quantity(expected_sales_for_calc, inventory_item, abc_class)

                # Calculate ROP/Min/Max for PO context
                calc_rop, calc_min, calc_max = self._calculate_reorder_min_max(
                    item_name, inventory_item, abc_class, int(self.po_period_var.get())
                ) if inventory_item is not None else (0, 0, 0)
                actual_qty = suggested_qty  # Default to suggested
                override_qty = 0  # User can override
                total_purchase_price = actual_qty * purchase_price
                
                # Update summary statistics
                total_cost += total_purchase_price
                abc_counts[abc_class] = abc_counts.get(abc_class, 0) + 1
                if abc_class == 'A':
                    high_priority_count += 1
                total_confidence += result.confidence if result.confidence else 0
                
                # Determine color based on inventory status
                # Red: Under 30 days on hand
                # Green: Within proper on-hand and reorder point values
                # Yellow: Need attention (between red and green)
                color_tag = "normal"
                if days_on_hand < 30:
                    color_tag = "red"
                elif days_on_hand >= 30 and days_on_hand <= 90 and total_available >= reorder_point:
                    color_tag = "green"
                else:
                    color_tag = "yellow"
                
                exclude_symbol = "\u2611" if item_name in self.excluded_items_po else "\u2610"
                item_id = self.po_forecast_tree.insert('', 'end', values=(
                    exclude_symbol,
                    item_name,
                    description,
                    abc_class,
                    f"${purchase_price:.2f}",
                    f"{qty_on_hand:.0f}",
                    f"{qty_on_order:.0f}",
                    f"{avg_daily_sales:.3f}",
                    f"{days_on_hand:.1f}",
                    f"{days_until_stockout:.1f}",
                    f"{calc_rop:.0f}",
                    f"{calc_min:.0f}",
                    f"{calc_max:.0f}",
                    f"{min_lot:.0f}",
                    f"{round_to:.0f}",
                    f"{(0 if (not is_active or is_special) else (avg_daily_sales * int(self.po_period_var.get()))):.0f}",
                    f"{suggested_qty:.0f}",
                    f"{actual_qty:.0f}",
                    f"{override_qty:.0f}",
                    f"${total_purchase_price:.2f}"
                ), tags=(color_tag,))
            
            self.update_po_summary()
            
        except Exception as e:
            import traceback
            print(f"Error updating PO forecast display: {e}")
            print(traceback.format_exc())
    
    def sort_po_forecast_tree(self, column):
        """Sort the purchase order forecast tree by column"""
        try:
            # Get all items
            items = [(self.po_forecast_tree.set(item, column), item) for item in self.po_forecast_tree.get_children('')]
            
            # Sort items
            reverse = False
            if self.po_forecast_sort_column == column:
                reverse = not self.po_forecast_sort_reverse
            else:
                reverse = False
            
            items.sort(key=lambda x: self._convert_to_sortable_value(x[0]), reverse=reverse)
            
            # Rearrange items
            for index, (val, item) in enumerate(items):
                self.po_forecast_tree.move(item, '', index)
            
            # Update sort state
            self.po_forecast_sort_column = column
            self.po_forecast_sort_reverse = reverse
            
        except Exception as e:
            print(f"Error sorting PO forecast tree: {e}")
    
    def update_po_summary(self):
        try:
            included_results = [r for r in getattr(self, 'po_forecast_results', []) if r.item_name not in self.excluded_items_po]
            total_items = len(included_results)
            abc_counts = {'A': 0, 'B': 0, 'C': 0}
            total_confidence = 0.0
            high_priority_count = 0
            for r in included_results:
                abc_counts[r.abc_class] = abc_counts.get(r.abc_class, 0) + 1
                total_confidence += (r.confidence if hasattr(r, 'confidence') else 0)
                if r.abc_class == 'A':
                    high_priority_count += 1
            avg_confidence = (total_confidence / total_items * 100) if total_items > 0 else 0
            total_cost = 0.0
            for item in self.po_forecast_tree.get_children():
                vals = self.po_forecast_tree.item(item, 'values')
                if not vals:
                    continue
                if vals[0] == '\u2611':
                    continue
                try:
                    price_str = vals[-1]
                    price = float(price_str.replace('$', '').replace(',', ''))
                    total_cost += price
                except Exception:
                    continue
            self.po_summary_vars['total_items'].set(f"Total Items: {total_items}")
            self.po_summary_vars['abc_distribution'].set(f"ABC Distribution: A:{abc_counts['A']}, B:{abc_counts['B']}, C:{abc_counts['C']}")
            self.po_summary_vars['total_cost'].set(f"Total Estimated Purchase Cost: ${total_cost:.2f}")
            self.po_summary_vars['avg_confidence'].set(f"Average Confidence: {avg_confidence:.1f}%")
            self.po_summary_vars['high_priority'].set(f"High Priority Items (A Class): {high_priority_count}")
        except Exception:
            pass
    
    def on_po_tree_click(self, event):
        try:
            region = self.po_forecast_tree.identify('region', event.x, event.y)
            if region != 'cell':
                return
            col = self.po_forecast_tree.identify_column(event.x)
            if col != '#1':
                return
            rowid = self.po_forecast_tree.identify_row(event.y)
            if not rowid:
                return
            values = list(self.po_forecast_tree.item(rowid, 'values'))
            if len(values) < 2:
                return
            item_name = values[1]
            if item_name in self.excluded_items_po:
                self.excluded_items_po.remove(item_name)
                values[0] = '\u2610'
            else:
                self.excluded_items_po.add(item_name)
                values[0] = '\u2611'
            self.po_forecast_tree.item(rowid, values=values)
            vendor = self.po_vendor_var.get() if hasattr(self, 'po_vendor_var') else 'All'
            self.excluded_po_by_vendor[vendor] = sorted(list(self.excluded_items_po))
            self.save_exclusions()
            self.update_po_summary()
        except Exception:
            pass
    
    def on_po_vendor_selection_change(self, event=None):
        """Handle vendor selection change in purchase orders tab"""
        selected_vendor = self.po_vendor_var.get()
        print(f"DEBUG: PO Vendor selection changed to: {selected_vendor}")
        
        # Update vendor information display
        if selected_vendor and selected_vendor != "All":
            self.update_vendor_info_display(selected_vendor)
            # Try to load cached forecast for this vendor
            self.load_cached_po_forecast_for_vendor(selected_vendor)
        else:
            # Clear vendor information display
            self.clear_vendor_info_display()
        # Load persisted exclusions for this vendor into the live set
        self.excluded_items_po = set(self.excluded_po_by_vendor.get(selected_vendor, []))
        self.update_po_forecast_display()
    
    def load_cached_po_forecast_for_vendor(self, vendor):
        """Load cached forecast for vendor in purchase orders tab"""
        try:
            print(f"DEBUG: Attempting to load cached PO forecast for vendor: {vendor}")
            cached_results = self.get_cached_forecast(vendor)
            
            if cached_results:
                print(f"DEBUG: Found cached PO results for {vendor}: {len(cached_results)} items")
                self.po_forecast_results = cached_results
                self.update_po_forecast_display()
                self.po_progress_label.config(text=f"Loaded cached forecast for {vendor}: {len(cached_results)} items")
            else:
                print(f"DEBUG: No cached PO forecast found for vendor: {vendor}")
                self.po_forecast_results = []
                self.update_po_forecast_display()
                self.po_progress_label.config(text=f"No cached forecast for {vendor}")
                
        except Exception as e:
            print(f"Error loading cached PO forecast for {vendor}: {e}")
    
    def update_vendor_info_display(self, vendor_name):
        """Update vendor information display including payment terms"""
        try:
            if not hasattr(self, 'vendor_data') or self.vendor_data is None:
                # Load vendor data if not already loaded
                filename = self.file_var.get()
                if filename and os.path.exists(filename):
                    self.vendor_data = self.data_manager.load_vendor_data(filename)
                else:
                    self.vendor_data = {}
            
            if vendor_name in self.vendor_data:
                vendor_info = self.vendor_data[vendor_name]
                
                # Update vendor information labels
                self.po_vendor_name_label.config(text=f"Vendor: {vendor_name}")
                self.po_vendor_terms_label.config(text=f"Payment Terms: {vendor_info.get('terms', 'N/A')}")
                self.po_vendor_company_label.config(text=f"Company: {vendor_info.get('company_name', 'N/A')}")
                
                print(f"DEBUG: Updated vendor info for {vendor_name}: {vendor_info}")
            else:
                # Vendor not found in vendor data
                self.po_vendor_name_label.config(text=f"Vendor: {vendor_name}")
                self.po_vendor_terms_label.config(text="Payment Terms: Not Found")
                self.po_vendor_company_label.config(text="Company: Not Found")
                print(f"DEBUG: Vendor {vendor_name} not found in vendor data")
                
        except Exception as e:
            print(f"Error updating vendor info display: {e}")
            self.po_vendor_name_label.config(text=f"Vendor: {vendor_name}")
            self.po_vendor_terms_label.config(text="Payment Terms: Error Loading")
            self.po_vendor_company_label.config(text="Company: Error Loading")
    
    def clear_vendor_info_display(self):
        """Clear vendor information display"""
        self.po_vendor_name_label.config(text="Vendor: Not Selected")
        self.po_vendor_terms_label.config(text="Payment Terms: -")
        self.po_vendor_company_label.config(text="Company: -")
    
    def clear_po_vendor_cache(self):
        """Clear purchase order vendor cache"""
        try:
            self.po_forecast_results = []
            self.update_po_forecast_display()
            self.po_progress_label.config(text="PO cache cleared")
            messagebox.showinfo("Success", "Purchase order cache cleared")
        except Exception as e:
            messagebox.showerror("Error", f"Error clearing PO cache: {str(e)}")
    
    def export_po_forecast(self):
        """Export purchase order forecast to Excel"""
        try:
            if not hasattr(self, 'po_forecast_results') or not self.po_forecast_results:
                messagebox.showwarning("Warning", "No purchase order forecast data to export")
                return
            
            filename = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
                title="Export Purchase Order Forecast"
            )
            
            if filename:
                # Get vendor information for export
                selected_vendor = self.po_vendor_var.get()
                vendor_info = {}
                if selected_vendor and selected_vendor != "All" and hasattr(self, 'vendor_data') and self.vendor_data:
                    vendor_info = self.vendor_data.get(selected_vendor, {})
                
                # Create DataFrame for export
                export_data = []
                for result in self.po_forecast_results:
                    # Get inventory item
                    inventory_item = None
                    if hasattr(self, 'inventory_data') and self.inventory_data is not None:
                        matching_items = self.inventory_data[self.inventory_data['full_name'] == result.item_name]
                        if not matching_items.empty:
                            inventory_item = matching_items.iloc[0].to_dict()
                    
                    # Extract values
                    item_name = result.item_name if result.item_name else "Unknown"
                    description = inventory_item.get('purchase_desc', '') if inventory_item else ''
                    abc_class = result.abc_class if result.abc_class else 'C'
                    purchase_price = inventory_item.get('purchase_cost', 0) if inventory_item else 0
                    qty_on_hand = inventory_item.get('qty_on_hand', 0) if inventory_item else 0
                    qty_on_order = inventory_item.get('qty_on_order', 0) if inventory_item else 0
                    qty_on_sales_order = inventory_item.get('qty_on_sales_order', 0) if inventory_item else 0
                    reorder_point = inventory_item.get('reorder_point', 0) if inventory_item else 0
                    min_lot = inventory_item.get('min_lot', 1) if inventory_item else 1
                    round_to = inventory_item.get('round_to', 1) if inventory_item else 1
                    
                    # Calculate metrics (stockout-adjusted)
                    avg_daily_sales = self._calculate_avg_daily_sales(item_name, inventory_item)
                    days_on_hand = self._calculate_days_on_hand(inventory_item, avg_daily_sales) if inventory_item else 0
                    total_available = qty_on_hand + qty_on_order - qty_on_sales_order
                    days_until_stockout = (total_available / avg_daily_sales) if avg_daily_sales > 0 else 999
                    
                    # Determine active/special flags
                    is_active = bool(inventory_item.get('is_active', True)) if inventory_item is not None else True
                    desc_lc = str(inventory_item.get('purchase_desc', '')).lower() if inventory_item is not None else ''
                    is_special = 'special' in desc_lc

                    # Calculate suggested quantity based on expected sales over PO period
                    expected_sales_period = max(0, avg_daily_sales * int(self.po_period_var.get()))
                    expected_sales_for_calc = 0 if (not is_active or is_special) else expected_sales_period
                    suggested_qty = self._calculate_suggested_quantity(expected_sales_for_calc, inventory_item, abc_class)
                    actual_qty = suggested_qty
                    override_qty = 0
                    total_purchase_price = actual_qty * purchase_price
                    # Calculate ROP/Min/Max for export row
                    calc_rop, calc_min, calc_max = self._calculate_reorder_min_max(
                        item_name, inventory_item, abc_class, int(self.po_period_var.get())
                    ) if inventory_item is not None else (0, 0, 0)
                    
                    export_data.append({
                        'Vendor': selected_vendor if selected_vendor != "All" else "All",
                        'Payment Terms': vendor_info.get('terms', 'N/A'),
                        'Company': vendor_info.get('company_name', 'N/A'),
                        'Item Number': item_name,
                        'Description': description,
                        'ABC': abc_class,
                        'Purchase Price': purchase_price,
                        'On Hand': qty_on_hand,
                        'On Order': qty_on_order,
                        'Avg Daily Sales': avg_daily_sales,
                        'Days On Hand': days_on_hand,
                        'Days Until Stockout': days_until_stockout,
                        'Reorder Point': calc_rop,
                        'Min Level': calc_min,
                        'Max Level': calc_max,
                        'Min Lot': min_lot,
                        'Round To': round_to,
                        'Expected Sales': 0 if (not is_active or is_special) else (avg_daily_sales * int(self.po_period_var.get())),
                        'Suggested Qty': suggested_qty,
                        'Actual Qty': actual_qty,
                        'Override Qty': override_qty,
                        'Total Purchase Price': total_purchase_price,
                        'Confidence': result.confidence if result.confidence else 0
                    })
                
                # Create DataFrame and export
                df = pd.DataFrame(export_data)
                df.to_excel(filename, index=False)
                
                messagebox.showinfo("Success", f"Purchase order forecast exported to {filename}")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error exporting purchase order forecast: {str(e)}")

def main():
    """Main application entry point"""
    root = tk.Tk()
    app = EnhancedForecastGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main() 