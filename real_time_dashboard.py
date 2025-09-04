#!/usr/bin/env python3
"""
Real-Time Dashboard Module
Provides interactive charts, drill-down capabilities, and live data updates
"""

import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import threading
import time
from typing import Dict, List, Optional, Tuple
import json
from dataclasses import dataclass
from collections import defaultdict

@dataclass
class DashboardMetrics:
    """Real-time dashboard metrics"""
    total_inventory_value: float = 0.0
    total_sales_today: float = 0.0
    low_stock_items: int = 0
    active_vendors: int = 0
    forecast_accuracy: float = 0.0
    top_selling_items: List[str] = None
    slow_moving_items: List[str] = None
    vendor_performance: Dict[str, float] = None
    
    def __post_init__(self):
        if self.top_selling_items is None:
            self.top_selling_items = []
        if self.slow_moving_items is None:
            self.slow_moving_items = []
        if self.vendor_performance is None:
            self.vendor_performance = {}

class RealTimeDashboard:
    """Real-time dashboard with interactive charts and drill-down capabilities"""
    
    def __init__(self, parent_frame: tk.Frame, data_manager, forecast_engine, pricing_analyzer):
        self.parent_frame = parent_frame
        self.data_manager = data_manager
        self.forecast_engine = forecast_engine
        self.pricing_analyzer = pricing_analyzer
        
        # Data storage
        self.sales_data = None
        self.inventory_data = None
        self.forecast_data = None
        self.current_metrics = DashboardMetrics()
        
        # Chart objects
        self.figures = {}
        self.canvases = {}
        self.chart_data = {}
        
        # Drill-down state
        self.drill_down_history = []
        self.current_view = "overview"
        
        # Update thread
        self.update_thread = None
        self.is_running = False
        
        self._create_dashboard()
        self._start_real_time_updates()
    
    def _create_dashboard(self):
        """Create the main dashboard layout"""
        # Main container
        self.main_frame = ttk.Frame(self.parent_frame)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Top metrics bar
        self._create_metrics_bar()
        
        # Chart area with notebook
        self._create_chart_notebook()
        
        # Control panel
        self._create_control_panel()
        
        # Status bar
        self._create_status_bar()
    
    def _create_metrics_bar(self):
        """Create the top metrics display bar"""
        metrics_frame = ttk.LabelFrame(self.main_frame, text="Real-Time Metrics", padding=10)
        metrics_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Create metric labels
        self.metric_labels = {}
        metrics = [
            ("inventory_value", "Total Inventory Value", "$0"),
            ("sales_today", "Sales Today", "$0"),
            ("low_stock", "Low Stock Items", "0"),
            ("vendors", "Active Vendors", "0"),
            ("accuracy", "Forecast Accuracy", "0%")
        ]
        
        for i, (key, label, default) in enumerate(metrics):
            frame = ttk.Frame(metrics_frame)
            frame.grid(row=0, column=i, padx=10, pady=5, sticky="ew")
            
            ttk.Label(frame, text=label, font=("Arial", 9, "bold")).pack()
            self.metric_labels[key] = ttk.Label(frame, text=default, font=("Arial", 12))
            self.metric_labels[key].pack()
        
        metrics_frame.columnconfigure((0,1,2,3,4), weight=1)
    
    def _create_chart_notebook(self):
        """Create the chart notebook with multiple tabs"""
        self.chart_notebook = ttk.Notebook(self.main_frame)
        self.chart_notebook.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Create chart tabs
        self._create_sales_trends_tab()
        self._create_inventory_analysis_tab()
        self._create_vendor_performance_tab()
        self._create_forecast_accuracy_tab()
        self._create_drill_down_tab()
    
    def _create_sales_trends_tab(self):
        """Create sales trends chart tab"""
        frame = ttk.Frame(self.chart_notebook)
        self.chart_notebook.add(frame, text="Sales Trends")
        
        # Controls
        controls_frame = ttk.Frame(frame)
        controls_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(controls_frame, text="Time Period:").pack(side=tk.LEFT, padx=(0, 5))
        self.sales_period_var = tk.StringVar(value="30")
        period_combo = ttk.Combobox(controls_frame, textvariable=self.sales_period_var, 
                                   values=["7", "30", "90", "365"], width=10)
        period_combo.pack(side=tk.LEFT, padx=(0, 10))
        period_combo.bind("<<ComboboxSelected>>", lambda e: self._update_sales_chart())
        
        ttk.Button(controls_frame, text="Refresh", 
                  command=self._update_sales_chart).pack(side=tk.LEFT)
        
        # Chart
        self._create_sales_chart(frame)
    
    def _create_sales_chart(self, parent_frame):
        """Create the sales trends chart"""
        chart_frame = ttk.Frame(parent_frame)
        chart_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create figure
        fig = Figure(figsize=(10, 6), dpi=100)
        self.figures['sales'] = fig
        
        # Create canvas
        canvas = FigureCanvasTkAgg(fig, chart_frame)
        self.canvases['sales'] = canvas
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Add toolbar
        toolbar = NavigationToolbar2Tk(canvas, chart_frame)
        toolbar.update()
        toolbar.pack()
        
        # Initial chart
        self._plot_sales_trends()
    
    def _plot_sales_trends(self):
        """Plot sales trends chart"""
        if self.sales_data is None:
            return
        
        fig = self.figures['sales']
        fig.clear()
        
        # Get period
        days = int(self.sales_period_var.get())
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # Filter data
        sales_df = self.sales_data.copy()
        sales_df['date'] = pd.to_datetime(sales_df['date'])
        mask = (sales_df['date'] >= start_date) & (sales_df['date'] <= end_date)
        filtered_sales = sales_df[mask]
        
        if filtered_sales.empty:
            ax = fig.add_subplot(111)
            ax.text(0.5, 0.5, 'No sales data for selected period', 
                   ha='center', va='center', transform=ax.transAxes)
            self.canvases['sales'].draw()
            return
        
        # Group by date
        daily_sales = filtered_sales.groupby(filtered_sales['date'].dt.date).agg({
            'amount': 'sum',
            'quantity': 'sum'
        }).reset_index()
        
        # Create subplots
        ax1 = fig.add_subplot(211)  # Sales amount
        ax2 = fig.add_subplot(212)  # Sales quantity
        
        # Plot sales amount
        ax1.plot(daily_sales['date'], daily_sales['amount'], 'b-', linewidth=2, marker='o')
        ax1.set_title(f'Sales Amount - Last {days} Days')
        ax1.set_ylabel('Amount ($)')
        ax1.grid(True, alpha=0.3)
        
        # Plot sales quantity
        ax2.plot(daily_sales['date'], daily_sales['quantity'], 'g-', linewidth=2, marker='s')
        ax2.set_title(f'Sales Quantity - Last {days} Days')
        ax2.set_ylabel('Quantity')
        ax2.set_xlabel('Date')
        ax2.grid(True, alpha=0.3)
        
        # Rotate x-axis labels
        for ax in [ax1, ax2]:
            ax.tick_params(axis='x', rotation=45)
        
        fig.tight_layout()
        self.canvases['sales'].draw()
    
    def _create_inventory_analysis_tab(self):
        """Create inventory analysis chart tab"""
        frame = ttk.Frame(self.chart_notebook)
        self.chart_notebook.add(frame, text="Inventory Analysis")
        
        # Controls
        controls_frame = ttk.Frame(frame)
        controls_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(controls_frame, text="Refresh", 
                  command=self._update_inventory_chart).pack(side=tk.LEFT)
        
        # Chart
        self._create_inventory_chart(frame)
    
    def _create_inventory_chart(self, parent_frame):
        """Create the inventory analysis chart"""
        chart_frame = ttk.Frame(parent_frame)
        chart_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create figure
        fig = Figure(figsize=(10, 8), dpi=100)
        self.figures['inventory'] = fig
        
        # Create canvas
        canvas = FigureCanvasTkAgg(fig, chart_frame)
        self.canvases['inventory'] = canvas
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Add toolbar
        toolbar = NavigationToolbar2Tk(canvas, chart_frame)
        toolbar.update()
        toolbar.pack()
        
        # Initial chart
        self._plot_inventory_analysis()
    
    def _plot_inventory_analysis(self):
        """Plot inventory analysis chart"""
        if self.inventory_data is None:
            return
        
        fig = self.figures['inventory']
        fig.clear()
        
        # Create subplots
        ax1 = fig.add_subplot(221)  # ABC Analysis
        ax2 = fig.add_subplot(222)  # Stock Levels
        ax3 = fig.add_subplot(223)  # Value Distribution
        ax4 = fig.add_subplot(224)  # Vendor Distribution
        
        # ABC Analysis
        inventory_df = self.inventory_data.copy()
        inventory_df['total_value'] = inventory_df['qty_on_hand'] * inventory_df['average_cost']
        inventory_df = inventory_df.sort_values('total_value', ascending=False)
        
        cumulative_value = inventory_df['total_value'].cumsum()
        total_value = inventory_df['total_value'].sum()
        cumulative_percentage = (cumulative_value / total_value) * 100
        
        # Assign ABC categories
        inventory_df['abc_category'] = 'C'
        inventory_df.loc[cumulative_percentage <= 80, 'abc_category'] = 'A'
        inventory_df.loc[(cumulative_percentage > 80) & (cumulative_percentage <= 95), 'abc_category'] = 'B'
        
        # Plot ABC distribution
        abc_counts = inventory_df['abc_category'].value_counts()
        colors = ['red', 'orange', 'blue']
        ax1.pie(abc_counts.values, labels=abc_counts.index, autopct='%1.1f%%', colors=colors)
        ax1.set_title('ABC Analysis Distribution')
        
        # Stock Levels
        low_stock = inventory_df[inventory_df['qty_on_hand'] <= inventory_df['reorder_point']]
        normal_stock = inventory_df[(inventory_df['qty_on_hand'] > inventory_df['reorder_point']) & 
                                  (inventory_df['qty_on_hand'] <= inventory_df['maximum'])]
        over_stock = inventory_df[inventory_df['qty_on_hand'] > inventory_df['maximum']]
        
        stock_levels = [len(low_stock), len(normal_stock), len(over_stock)]
        stock_labels = ['Low Stock', 'Normal', 'Over Stock']
        stock_colors = ['red', 'green', 'orange']
        
        ax2.bar(stock_labels, stock_levels, color=stock_colors)
        ax2.set_title('Stock Level Distribution')
        ax2.set_ylabel('Number of Items')
        
        # Value Distribution
        ax3.hist(inventory_df['total_value'], bins=20, alpha=0.7, color='skyblue')
        ax3.set_title('Inventory Value Distribution')
        ax3.set_xlabel('Total Value ($)')
        ax3.set_ylabel('Number of Items')
        
        # Vendor Distribution
        vendor_counts = inventory_df['vendor'].value_counts().head(10)
        ax4.barh(range(len(vendor_counts)), vendor_counts.values)
        ax4.set_yticks(range(len(vendor_counts)))
        ax4.set_yticklabels(vendor_counts.index)
        ax4.set_title('Top 10 Vendors by Item Count')
        ax4.set_xlabel('Number of Items')
        
        fig.tight_layout()
        self.canvases['inventory'].draw()
    
    def _create_vendor_performance_tab(self):
        """Create vendor performance chart tab"""
        frame = ttk.Frame(self.chart_notebook)
        self.chart_notebook.add(frame, text="Vendor Performance")
        
        # Chart
        self._create_vendor_chart(frame)
    
    def _create_vendor_chart(self, parent_frame):
        """Create the vendor performance chart"""
        chart_frame = ttk.Frame(parent_frame)
        chart_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create figure
        fig = Figure(figsize=(10, 6), dpi=100)
        self.figures['vendor'] = fig
        
        # Create canvas
        canvas = FigureCanvasTkAgg(fig, chart_frame)
        self.canvases['vendor'] = canvas
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Add toolbar
        toolbar = NavigationToolbar2Tk(canvas, chart_frame)
        toolbar.update()
        toolbar.pack()
        
        # Initial chart
        self._plot_vendor_performance()
    
    def _plot_vendor_performance(self):
        """Plot vendor performance chart"""
        if self.sales_data is None or self.inventory_data is None:
            return
        
        fig = self.figures['vendor']
        fig.clear()
        
        # Merge sales and inventory data
        sales_df = self.sales_data.copy()
        inventory_df = self.inventory_data.copy()
        
        # Group sales by vendor
        vendor_sales = sales_df.groupby('vendor').agg({
            'amount': 'sum',
            'quantity': 'sum'
        }).reset_index()
        
        # Get vendor inventory counts
        vendor_inventory = inventory_df.groupby('vendor').size().reset_index(name='item_count')
        
        # Merge
        vendor_performance = vendor_sales.merge(vendor_inventory, on='vendor', how='outer')
        vendor_performance = vendor_performance.fillna(0)
        
        # Create subplots
        ax1 = fig.add_subplot(121)  # Sales by vendor
        ax2 = fig.add_subplot(122)  # Items per vendor
        
        # Sales by vendor
        top_vendors = vendor_performance.nlargest(10, 'amount')
        ax1.barh(range(len(top_vendors)), top_vendors['amount'])
        ax1.set_yticks(range(len(top_vendors)))
        ax1.set_yticklabels(top_vendors['vendor'])
        ax1.set_title('Top 10 Vendors by Sales')
        ax1.set_xlabel('Sales Amount ($)')
        
        # Items per vendor
        top_vendors_items = vendor_performance.nlargest(10, 'item_count')
        ax2.barh(range(len(top_vendors_items)), top_vendors_items['item_count'])
        ax2.set_yticks(range(len(top_vendors_items)))
        ax2.set_yticklabels(top_vendors_items['vendor'])
        ax2.set_title('Top 10 Vendors by Item Count')
        ax2.set_xlabel('Number of Items')
        
        fig.tight_layout()
        self.canvases['vendor'].draw()
    
    def _create_forecast_accuracy_tab(self):
        """Create forecast accuracy chart tab"""
        frame = ttk.Frame(self.chart_notebook)
        self.chart_notebook.add(frame, text="Forecast Accuracy")
        
        # Chart
        self._create_forecast_chart(frame)
    
    def _create_forecast_chart(self, parent_frame):
        """Create the forecast accuracy chart"""
        chart_frame = ttk.Frame(parent_frame)
        chart_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create figure
        fig = Figure(figsize=(10, 6), dpi=100)
        self.figures['forecast'] = fig
        
        # Create canvas
        canvas = FigureCanvasTkAgg(fig, chart_frame)
        self.canvases['forecast'] = canvas
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Add toolbar
        toolbar = NavigationToolbar2Tk(canvas, chart_frame)
        toolbar.update()
        toolbar.pack()
        
        # Initial chart
        self._plot_forecast_accuracy()
    
    def _plot_forecast_accuracy(self):
        """Plot forecast accuracy chart"""
        if self.forecast_data is None:
            return
        
        fig = self.figures['forecast']
        fig.clear()
        
        # Create placeholder for now
        ax = fig.add_subplot(111)
        ax.text(0.5, 0.5, 'Forecast accuracy analysis\n(To be implemented)', 
               ha='center', va='center', transform=ax.transAxes, fontsize=14)
        ax.set_title('Forecast Accuracy Analysis')
        
        self.canvases['forecast'].draw()
    
    def _create_drill_down_tab(self):
        """Create drill-down analysis tab"""
        frame = ttk.Frame(self.chart_notebook)
        self.chart_notebook.add(frame, text="Drill-Down Analysis")
        
        # Controls
        controls_frame = ttk.Frame(frame)
        controls_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(controls_frame, text="Drill-Down Level:").pack(side=tk.LEFT, padx=(0, 5))
        self.drill_level_var = tk.StringVar(value="vendor")
        drill_combo = ttk.Combobox(controls_frame, textvariable=self.drill_level_var,
                                  values=["vendor", "item", "category"], width=15)
        drill_combo.pack(side=tk.LEFT, padx=(0, 10))
        drill_combo.bind("<<ComboboxSelected>>", lambda e: self._update_drill_down())
        
        ttk.Button(controls_frame, text="Refresh", 
                  command=self._update_drill_down).pack(side=tk.LEFT)
        
        # Drill-down tree
        self._create_drill_down_tree(frame)
    
    def _create_drill_down_tree(self, parent_frame):
        """Create drill-down tree view"""
        tree_frame = ttk.Frame(parent_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create treeview
        columns = ('Level', 'Name', 'Value', 'Count', 'Trend')
        self.drill_tree = ttk.Treeview(tree_frame, columns=columns, show='tree headings')
        
        # Configure columns
        self.drill_tree.heading('Level', text='Level')
        self.drill_tree.heading('Name', text='Name')
        self.drill_tree.heading('Value', text='Value')
        self.drill_tree.heading('Count', text='Count')
        self.drill_tree.heading('Trend', text='Trend')
        
        self.drill_tree.column('Level', width=100)
        self.drill_tree.column('Name', width=200)
        self.drill_tree.column('Value', width=100)
        self.drill_tree.column('Count', width=100)
        self.drill_tree.column('Trend', width=100)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.drill_tree.yview)
        self.drill_tree.configure(yscrollcommand=scrollbar.set)
        
        # Pack
        self.drill_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Bind double-click for drill-down
        self.drill_tree.bind("<Double-1>", self._on_drill_down_select)
        
        # Initial data
        self._update_drill_down()
    
    def _update_drill_down(self):
        """Update drill-down tree data"""
        if self.sales_data is None:
            return
        
        # Clear existing items
        for item in self.drill_tree.get_children():
            self.drill_tree.delete(item)
        
        level = self.drill_level_var.get()
        
        if level == "vendor":
            self._populate_vendor_drill_down()
        elif level == "item":
            self._populate_item_drill_down()
        elif level == "category":
            self._populate_category_drill_down()
    
    def _populate_vendor_drill_down(self):
        """Populate vendor drill-down data"""
        if self.sales_data is None:
            return
        
        sales_df = self.sales_data.copy()
        vendor_stats = sales_df.groupby('vendor').agg({
            'amount': ['sum', 'count'],
            'quantity': 'sum'
        }).reset_index()
        
        vendor_stats.columns = ['vendor', 'total_amount', 'transaction_count', 'total_quantity']
        vendor_stats = vendor_stats.sort_values('total_amount', ascending=False)
        
        for _, row in vendor_stats.iterrows():
            trend = "↗" if row['total_amount'] > vendor_stats['total_amount'].mean() else "↘"
            self.drill_tree.insert('', 'end', values=(
                'Vendor',
                row['vendor'],
                f"${row['total_amount']:,.2f}",
                row['transaction_count'],
                trend
            ))
    
    def _populate_item_drill_down(self):
        """Populate item drill-down data"""
        if self.sales_data is None:
            return
        
        sales_df = self.sales_data.copy()
        item_stats = sales_df.groupby('item_name').agg({
            'amount': ['sum', 'count'],
            'quantity': 'sum'
        }).reset_index()
        
        item_stats.columns = ['item_name', 'total_amount', 'transaction_count', 'total_quantity']
        item_stats = item_stats.sort_values('total_amount', ascending=False)
        
        for _, row in item_stats.head(50).iterrows():  # Top 50 items
            trend = "↗" if row['total_amount'] > item_stats['total_amount'].mean() else "↘"
            self.drill_tree.insert('', 'end', values=(
                'Item',
                row['item_name'][:30] + "..." if len(row['item_name']) > 30 else row['item_name'],
                f"${row['total_amount']:,.2f}",
                row['transaction_count'],
                trend
            ))
    
    def _populate_category_drill_down(self):
        """Populate category drill-down data"""
        if self.sales_data is None:
            return
        
        # For now, use vendor as category
        self._populate_vendor_drill_down()
    
    def _on_drill_down_select(self, event):
        """Handle drill-down selection"""
        selection = self.drill_tree.selection()
        if not selection:
            return
        
        item = self.drill_tree.item(selection[0])
        values = item['values']
        
        if values:
            level = values[0]
            name = values[1]
            
            # Store drill-down history
            self.drill_down_history.append({
                'level': level,
                'name': name,
                'timestamp': datetime.now()
            })
            
            # Show detailed view
            self._show_detailed_view(level, name)
    
    def _show_detailed_view(self, level: str, name: str):
        """Show detailed view for selected item"""
        # Create new window for detailed view
        detail_window = tk.Toplevel(self.parent_frame)
        detail_window.title(f"Detailed View: {name}")
        detail_window.geometry("800x600")
        
        # Add detailed information
        ttk.Label(detail_window, text=f"Detailed Analysis for {name}", 
                 font=("Arial", 14, "bold")).pack(pady=10)
        
        # Create notebook for different views
        notebook = ttk.Notebook(detail_window)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Sales history tab
        sales_frame = ttk.Frame(notebook)
        notebook.add(sales_frame, text="Sales History")
        self._create_sales_history_view(sales_frame, level, name)
        
        # Inventory status tab
        inventory_frame = ttk.Frame(notebook)
        notebook.add(inventory_frame, text="Inventory Status")
        self._create_inventory_status_view(inventory_frame, level, name)
        
        # Forecast tab
        forecast_frame = ttk.Frame(notebook)
        notebook.add(forecast_frame, text="Forecast")
        self._create_forecast_view(forecast_frame, level, name)
    
    def _create_sales_history_view(self, parent_frame, level: str, name: str):
        """Create sales history view"""
        if self.sales_data is None:
            return
        
        # Filter data based on level and name
        if level == "Vendor":
            filtered_data = self.sales_data[self.sales_data['vendor'] == name]
        elif level == "Item":
            filtered_data = self.sales_data[self.sales_data['item_name'] == name]
        else:
            filtered_data = self.sales_data
        
        # Create treeview
        columns = ('Date', 'Transaction', 'Quantity', 'Amount', 'Vendor')
        tree = ttk.Treeview(parent_frame, columns=columns, show='headings')
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(parent_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        # Pack
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Populate data
        for _, row in filtered_data.head(100).iterrows():  # Show top 100 records
            tree.insert('', 'end', values=(
                row['date'],
                row['txn_id'],
                row['quantity'],
                f"${row['amount']:.2f}",
                row['vendor']
            ))
    
    def _create_inventory_status_view(self, parent_frame, level: str, name: str):
        """Create inventory status view"""
        if self.inventory_data is None:
            return
        
        # Filter inventory data
        if level == "Vendor":
            filtered_data = self.inventory_data[self.inventory_data['vendor'] == name]
        elif level == "Item":
            filtered_data = self.inventory_data[self.inventory_data['item_name'] == name]
        else:
            filtered_data = self.inventory_data
        
        # Create treeview
        columns = ('Item', 'On Hand', 'On Order', 'Reorder Point', 'Max', 'Cost', 'Value')
        tree = ttk.Treeview(parent_frame, columns=columns, show='headings')
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(parent_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        # Pack
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Populate data
        for _, row in filtered_data.iterrows():
            value = row['qty_on_hand'] * row['average_cost']
            tree.insert('', 'end', values=(
                row['item_name'],
                row['qty_on_hand'],
                row['qty_on_order'],
                row['reorder_point'],
                row['maximum'],
                f"${row['average_cost']:.2f}",
                f"${value:.2f}"
            ))
    
    def _create_forecast_view(self, parent_frame, level: str, name: str):
        """Create forecast view"""
        ttk.Label(parent_frame, text="Forecast analysis for selected item/vendor", 
                 font=("Arial", 12)).pack(pady=20)
        
        # Placeholder for forecast analysis
        ttk.Label(parent_frame, text="Forecast functionality to be implemented", 
                 font=("Arial", 10)).pack()
    
    def _create_control_panel(self):
        """Create the control panel"""
        control_frame = ttk.LabelFrame(self.main_frame, text="Dashboard Controls", padding=10)
        control_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Left side controls
        left_frame = ttk.Frame(control_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        ttk.Button(left_frame, text="Refresh All Charts", 
                  command=self._refresh_all_charts).pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(left_frame, text="Export Dashboard", 
                  command=self._export_dashboard).pack(side=tk.LEFT, padx=(0, 10))
        
        # Right side controls
        right_frame = ttk.Frame(control_frame)
        right_frame.pack(side=tk.RIGHT)
        
        self.auto_refresh_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(right_frame, text="Auto Refresh", 
                       variable=self.auto_refresh_var).pack(side=tk.RIGHT)
    
    def _create_status_bar(self):
        """Create the status bar"""
        self.status_bar = ttk.Label(self.main_frame, text="Dashboard Ready", 
                                   relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(fill=tk.X, side=tk.BOTTOM)
    
    def _start_real_time_updates(self):
        """Start real-time update thread"""
        self.is_running = True
        self.update_thread = threading.Thread(target=self._update_loop, daemon=True)
        self.update_thread.start()
    
    def _update_loop(self):
        """Main update loop for real-time data"""
        while self.is_running:
            try:
                # Update metrics
                self._update_metrics()
                
                # Update charts if auto-refresh is enabled
                if self.auto_refresh_var.get():
                    self._update_charts()
                
                # Update status
                self._update_status()
                
                # Sleep for 30 seconds
                time.sleep(30)
                
            except Exception as e:
                print(f"Dashboard update error: {e}")
                time.sleep(60)  # Wait longer on error
    
    def _update_metrics(self):
        """Update real-time metrics"""
        if self.sales_data is None or self.inventory_data is None:
            return
        
        try:
            # Calculate metrics
            total_inventory_value = (self.inventory_data['qty_on_hand'] * 
                                   self.inventory_data['average_cost']).sum()
            
            # Sales today
            today = datetime.now().date()
            today_sales = self.sales_data[
                pd.to_datetime(self.sales_data['date']).dt.date == today
            ]['amount'].sum()
            
            # Low stock items
            low_stock_count = len(self.inventory_data[
                self.inventory_data['qty_on_hand'] <= self.inventory_data['reorder_point']
            ])
            
            # Active vendors
            active_vendors = self.inventory_data['vendor'].nunique()
            
            # Update labels
            self.metric_labels['inventory_value'].config(text=f"${total_inventory_value:,.2f}")
            self.metric_labels['sales_today'].config(text=f"${today_sales:,.2f}")
            self.metric_labels['low_stock'].config(text=str(low_stock_count))
            self.metric_labels['vendors'].config(text=str(active_vendors))
            
        except Exception as e:
            print(f"Error updating metrics: {e}")
    
    def _update_charts(self):
        """Update all charts"""
        try:
            self._plot_sales_trends()
            self._plot_inventory_analysis()
            self._plot_vendor_performance()
            self._plot_forecast_accuracy()
            self._update_drill_down()
        except Exception as e:
            print(f"Error updating charts: {e}")
    
    def _update_status(self):
        """Update status bar"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.status_bar.config(text=f"Last updated: {timestamp}")
    
    def _refresh_all_charts(self):
        """Refresh all charts manually"""
        self._update_charts()
        self._update_status()
    
    def _export_dashboard(self):
        """Export dashboard data"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"dashboard_export_{timestamp}.json"
            
            export_data = {
                'timestamp': timestamp,
                'metrics': {
                    'total_inventory_value': self.metric_labels['inventory_value']['text'],
                    'sales_today': self.metric_labels['sales_today']['text'],
                    'low_stock_items': self.metric_labels['low_stock']['text'],
                    'active_vendors': self.metric_labels['vendors']['text']
                },
                'drill_down_history': self.drill_down_history
            }
            
            with open(filename, 'w') as f:
                json.dump(export_data, f, indent=2, default=str)
            
            messagebox.showinfo("Export Complete", f"Dashboard exported to {filename}")
            
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export dashboard: {e}")
    
    def _update_sales_chart(self):
        """Update sales chart"""
        self._plot_sales_trends()
    
    def _update_inventory_chart(self):
        """Update inventory chart"""
        self._plot_inventory_analysis()
    
    def update_data(self, sales_data=None, inventory_data=None, forecast_data=None):
        """Update dashboard data"""
        if sales_data is not None:
            self.sales_data = sales_data
        if inventory_data is not None:
            self.inventory_data = inventory_data
        if forecast_data is not None:
            self.forecast_data = forecast_data
        
        # Update immediately
        self._update_metrics()
        self._update_charts()
    
    def stop(self):
        """Stop the dashboard"""
        self.is_running = False
        if self.update_thread:
            self.update_thread.join(timeout=5) 