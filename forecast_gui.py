#!/usr/bin/env python3
"""
Forecasting System GUI - User-friendly interface for sales forecasting and analysis
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import seaborn as sns
from datetime import datetime
import threading
from pathlib import Path

from data_manager import DataManager
from forecast_engine import ForecastEngine

class ForecastingGUI:
    """
    Comprehensive GUI for the forecasting system
    """
    
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced Sales Forecasting System")
        self.root.geometry("1200x800")
        
        # Initialize components
        self.dm = DataManager()
        self.fe = ForecastEngine(self.dm)
        self.sales_data = None
        self.inventory_data = None
        self.current_vendor = None
        
        # Setup GUI
        self.setup_gui()
        
    def setup_gui(self):
        """Setup the main GUI components"""
        # Create notebook for tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create tabs
        self.setup_data_tab()
        self.setup_trends_tab()
        self.setup_forecast_tab()
        self.setup_vendor_tab()
        self.setup_inventory_tab()
        
    def setup_data_tab(self):
        """Setup data loading tab"""
        data_frame = ttk.Frame(self.notebook)
        self.notebook.add(data_frame, text="📊 Data Loading")
        
        # File selection
        file_frame = ttk.LabelFrame(data_frame, text="Excel File Selection", padding=10)
        file_frame.pack(fill='x', padx=10, pady=5)
        
        self.file_path_var = tk.StringVar()
        ttk.Label(file_frame, text="Excel File:").pack(anchor='w')
        
        file_select_frame = ttk.Frame(file_frame)
        file_select_frame.pack(fill='x', pady=5)
        
        ttk.Entry(file_select_frame, textvariable=self.file_path_var, width=60).pack(side='left', padx=(0, 5))
        ttk.Button(file_select_frame, text="Browse", command=self.browse_file).pack(side='left')
        
        # Data loading controls
        load_frame = ttk.LabelFrame(data_frame, text="Data Loading", padding=10)
        load_frame.pack(fill='x', padx=10, pady=5)
        
        self.start_year_var = tk.IntVar(value=2018)
        ttk.Label(load_frame, text="Start Year:").pack(anchor='w')
        ttk.Entry(load_frame, textvariable=self.start_year_var, width=10).pack(anchor='w', pady=2)
        
        self.progress_var = tk.StringVar(value="Ready to load data")
        ttk.Label(load_frame, textvariable=self.progress_var).pack(anchor='w', pady=5)
        
        ttk.Button(load_frame, text="Load Historical Data", command=self.load_data).pack(pady=5)
        
        # Status display
        status_frame = ttk.LabelFrame(data_frame, text="Data Status", padding=10)
        status_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        self.status_text = tk.Text(status_frame, height=10, wrap='word')
        scrollbar = ttk.Scrollbar(status_frame, orient='vertical', command=self.status_text.yview)
        self.status_text.configure(yscrollcommand=scrollbar.set)
        
        self.status_text.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
    def setup_trends_tab(self):
        """Setup trends analysis tab"""
        trends_frame = ttk.Frame(self.notebook)
        self.notebook.add(trends_frame, text="📈 Trend Analysis")
        
        # Analysis controls
        controls_frame = ttk.LabelFrame(trends_frame, text="Analysis Controls", padding=10)
        controls_frame.pack(fill='x', padx=10, pady=5)
        
        # Vendor selection
        vendor_frame = ttk.Frame(controls_frame)
        vendor_frame.pack(fill='x', pady=5)
        
        ttk.Label(vendor_frame, text="Vendor:").pack(side='left')
        self.vendor_var = tk.StringVar()
        self.vendor_combo = ttk.Combobox(vendor_frame, textvariable=self.vendor_var, width=40)
        self.vendor_combo.pack(side='left', padx=5)
        
        ttk.Button(vendor_frame, text="Analyze Trends", command=self.analyze_trends).pack(side='left', padx=5)
        
        # Results display
        results_frame = ttk.LabelFrame(trends_frame, text="Trend Analysis Results", padding=10)
        results_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Create notebook for results
        self.trends_notebook = ttk.Notebook(results_frame)
        self.trends_notebook.pack(fill='both', expand=True)
        
        # Summary tab
        self.summary_frame = ttk.Frame(self.trends_notebook)
        self.trends_notebook.add(self.summary_frame, text="Summary")
        
        # Chart tab
        self.chart_frame = ttk.Frame(self.trends_notebook)
        self.trends_notebook.add(self.chart_frame, text="Charts")
        
    def setup_forecast_tab(self):
        """Setup forecasting tab"""
        forecast_frame = ttk.Frame(self.notebook)
        self.notebook.add(forecast_frame, text="🔮 Forecasting")
        
        # Forecast controls
        controls_frame = ttk.LabelFrame(forecast_frame, text="Forecast Settings", padding=10)
        controls_frame.pack(fill='x', padx=10, pady=5)
        
        # Periods
        periods_frame = ttk.Frame(controls_frame)
        periods_frame.pack(fill='x', pady=5)
        
        ttk.Label(periods_frame, text="Forecast Periods:").pack(side='left')
        self.periods_var = tk.IntVar(value=12)
        ttk.Entry(periods_frame, textvariable=self.periods_var, width=10).pack(side='left', padx=5)
        
        # Method selection
        method_frame = ttk.Frame(controls_frame)
        method_frame.pack(fill='x', pady=5)
        
        ttk.Label(method_frame, text="Method:").pack(side='left')
        self.method_var = tk.StringVar(value='all')
        method_combo = ttk.Combobox(method_frame, textvariable=self.method_var, 
                                   values=['all', 'linear', 'seasonal', 'moving_average', 'exponential'])
        method_combo.pack(side='left', padx=5)
        
        # Active items only checkbox
        self.active_items_only_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(method_frame, text="Active Items Only", 
                       variable=self.active_items_only_var).pack(side='left', padx=10)
        
        ttk.Button(method_frame, text="Generate Forecast", command=self.generate_forecast).pack(side='left', padx=5)
        
        # Results display
        results_frame = ttk.LabelFrame(forecast_frame, text="Forecast Results", padding=10)
        results_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        self.forecast_text = tk.Text(results_frame, wrap='word')
        forecast_scrollbar = ttk.Scrollbar(results_frame, orient='vertical', command=self.forecast_text.yview)
        self.forecast_text.configure(yscrollcommand=forecast_scrollbar.set)
        
        self.forecast_text.pack(side='left', fill='both', expand=True)
        forecast_scrollbar.pack(side='right', fill='y')
        
    def setup_vendor_tab(self):
        """Setup vendor analysis tab"""
        vendor_frame = ttk.Frame(self.notebook)
        self.notebook.add(vendor_frame, text="🏢 Vendor Analysis")
        
        # Vendor selection
        selection_frame = ttk.LabelFrame(vendor_frame, text="Vendor Selection", padding=10)
        selection_frame.pack(fill='x', padx=10, pady=5)
        
        vendor_select_frame = ttk.Frame(selection_frame)
        vendor_select_frame.pack(fill='x', pady=5)
        
        ttk.Label(vendor_select_frame, text="Select Vendor:").pack(side='left')
        self.vendor_analysis_var = tk.StringVar()
        self.vendor_analysis_combo = ttk.Combobox(vendor_select_frame, textvariable=self.vendor_analysis_var, width=40)
        self.vendor_analysis_combo.pack(side='left', padx=5)
        
        ttk.Button(vendor_select_frame, text="Analyze Vendor", command=self.analyze_vendor).pack(side='left', padx=5)
        
        # Results display
        results_frame = ttk.LabelFrame(vendor_frame, text="Vendor Analysis Results", padding=10)
        results_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        self.vendor_text = tk.Text(results_frame, wrap='word')
        vendor_scrollbar = ttk.Scrollbar(results_frame, orient='vertical', command=self.vendor_text.yview)
        self.vendor_text.configure(yscrollcommand=vendor_scrollbar.set)
        
        self.vendor_text.pack(side='left', fill='both', expand=True)
        vendor_scrollbar.pack(side='right', fill='y')
        
    def setup_inventory_tab(self):
        """Setup inventory recommendations tab"""
        inventory_frame = ttk.Frame(self.notebook)
        self.notebook.add(inventory_frame, text="📦 Inventory")
        
        # Controls
        controls_frame = ttk.LabelFrame(inventory_frame, text="Inventory Analysis", padding=10)
        controls_frame.pack(fill='x', padx=10, pady=5)
        
        ttk.Button(controls_frame, text="Generate Recommendations", command=self.generate_recommendations).pack(pady=5)
        
        # Results display
        results_frame = ttk.LabelFrame(inventory_frame, text="Inventory Recommendations", padding=10)
        results_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Create treeview for recommendations
        columns = ('Item', 'Current Stock', 'Recommendation', 'Forecasted Demand', 'Reorder Qty')
        self.inventory_tree = ttk.Treeview(results_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            self.inventory_tree.heading(col, text=col)
            self.inventory_tree.column(col, width=150)
        
        inventory_scrollbar = ttk.Scrollbar(results_frame, orient='vertical', command=self.inventory_tree.yview)
        self.inventory_tree.configure(yscrollcommand=inventory_scrollbar.set)
        
        self.inventory_tree.pack(side='left', fill='both', expand=True)
        inventory_scrollbar.pack(side='right', fill='y')
        
    def browse_file(self):
        """Browse for Excel file"""
        filename = filedialog.askopenfilename(
            title="Select Excel File",
            filetypes=[("Excel files", "*.xlsx *.xlsm"), ("All files", "*.*")]
        )
        if filename:
            self.file_path_var.set(filename)
            
    def load_data(self):
        """Load historical data in background thread"""
        if not self.file_path_var.get():
            messagebox.showerror("Error", "Please select an Excel file first.")
            return
            
        def load_thread():
            try:
                self.progress_var.set("Loading sales data...")
                self.root.update()
                
                # Load sales data
                self.sales_data = self.dm.load_sales_data_by_year_incremental(
                    self.file_path_var.get(), 
                    start_year=self.start_year_var.get(),
                    show_progress=False
                )
                
                self.progress_var.set("Loading inventory data...")
                self.root.update()
                
                # Load inventory data
                self.inventory_data = self.dm.load_inventory_data_efficient(self.file_path_var.get())
                
                # Get vendors
                vendors = self.dm.get_available_vendors(self.file_path_var.get())
                
                self.progress_var.set("Data loading complete!")
                
                # Update GUI
                self.root.after(0, self.update_after_loading, vendors)
                
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Error", f"Error loading data: {e}"))
                self.progress_var.set("Error loading data")
        
        threading.Thread(target=load_thread, daemon=True).start()
        
    def update_after_loading(self, vendors):
        """Update GUI after data loading"""
        # Update status
        status_text = f"Data Loading Complete!\n\n"
        status_text += f"Sales Records: {len(self.sales_data):,}\n"
        status_text += f"Inventory Items: {len(self.inventory_data):,}\n"
        status_text += f"Available Vendors: {len(vendors):,}\n\n"
        
        if len(self.sales_data) > 0:
            status_text += f"Date Range: {self.sales_data['year'].min()} - {self.sales_data['year'].max()}\n"
            status_text += f"Total Sales Amount: ${self.sales_data['SalesReceiptLineAmount'].sum():,.2f}\n"
            status_text += f"Total Quantity: {self.sales_data['SalesReceiptLineQuantity'].sum():,.0f}\n"
        
        self.status_text.delete(1.0, tk.END)
        self.status_text.insert(1.0, status_text)
        
        # Update vendor dropdowns
        vendor_list = [""] + vendors[:50]  # Limit to first 50 vendors
        self.vendor_combo['values'] = vendor_list
        self.vendor_analysis_combo['values'] = vendor_list
        
        messagebox.showinfo("Success", "Data loaded successfully!")
        
    def analyze_trends(self):
        """Analyze sales trends"""
        if self.sales_data is None:
            messagebox.showerror("Error", "Please load data first.")
            return
            
        try:
            vendor = self.vendor_var.get() if self.vendor_var.get() else None
            
            # Analyze trends
            trends = self.fe.analyze_sales_trends(self.sales_data, vendor=vendor)
            
            if 'error' in trends:
                messagebox.showerror("Error", trends['error'])
                return
                
            # Display results
            self.display_trend_results(trends)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error analyzing trends: {e}")
            
    def display_trend_results(self, trends):
        """Display trend analysis results"""
        # Clear previous content
        for widget in self.summary_frame.winfo_children():
            widget.destroy()
            
        # Create summary display
        summary_text = f"Trend Analysis Results\n"
        summary_text += "=" * 40 + "\n\n"
        
        summary_text += f"Total Records: {trends['total_records']:,}\n"
        summary_text += f"Trend Direction: {trends['trends']['trend_direction']}\n"
        summary_text += f"Quantity Growth: {trends['trends']['quantity_growth_pct']:.1f}%\n"
        summary_text += f"Amount Growth: {trends['trends']['amount_growth_pct']:.1f}%\n"
        summary_text += f"Quantity Volatility: {trends['trends']['quantity_volatility']:.2f}\n"
        summary_text += f"Amount Volatility: {trends['trends']['amount_volatility']:.2f}\n\n"
        
        summary_text += f"Summary Statistics:\n"
        summary_text += f"  Total Quantity: {trends['summary']['total_quantity']:,.0f}\n"
        summary_text += f"  Total Amount: ${trends['summary']['total_amount']:,.2f}\n"
        summary_text += f"  Average Quantity: {trends['summary']['avg_quantity']:.2f}\n"
        summary_text += f"  Average Amount: ${trends['summary']['avg_amount']:.2f}\n"
        summary_text += f"  Unique Items: {trends['summary']['unique_items']:,}\n"
        
        summary_label = ttk.Label(self.summary_frame, text=summary_text, justify='left')
        summary_label.pack(anchor='w', padx=10, pady=10)
        
        # Create chart
        self.create_trend_chart(trends['monthly_data'])
        
    def create_trend_chart(self, monthly_data):
        """Create trend chart"""
        # Clear previous chart
        for widget in self.chart_frame.winfo_children():
            widget.destroy()
            
        if not monthly_data:
            return
            
        # Create figure
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8))
        
        # Prepare data
        df = pd.DataFrame(monthly_data)
        df['month'] = pd.to_datetime(df['month'], format='%Y-%m')
        
        # Quantity chart
        ax1.plot(df['month'], df['SalesReceiptLineQuantity'], marker='o')
        ax1.set_title('Monthly Sales Quantity')
        ax1.set_ylabel('Quantity')
        ax1.tick_params(axis='x', rotation=45)
        
        # Amount chart
        ax2.plot(df['month'], df['SalesReceiptLineAmount'], marker='o', color='orange')
        ax2.set_title('Monthly Sales Amount')
        ax2.set_ylabel('Amount ($)')
        ax2.tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        
        # Embed in tkinter
        canvas = FigureCanvasTkAgg(fig, self.chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True)
        
    def generate_forecast(self):
        """Generate sales forecast"""
        if self.sales_data is None:
            messagebox.showerror("Error", "Please load data first.")
            return
            
        try:
            vendor = self.vendor_var.get() if self.vendor_var.get() else None
            
            # Generate forecast
            forecast = self.fe.generate_forecast(
                self.sales_data,
                forecast_periods=self.periods_var.get(),
                vendor=vendor,
                method=self.method_var.get(),
                active_items_only=self.active_items_only_var.get()
            )
            
            if 'error' in forecast:
                messagebox.showerror("Error", forecast['error'])
                return
                
            # Display results
            self.display_forecast_results(forecast)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error generating forecast: {e}")
            
    def display_forecast_results(self, forecast):
        """Display forecast results"""
        self.forecast_text.delete(1.0, tk.END)
        
        result_text = f"Forecast Results\n"
        result_text += "=" * 40 + "\n\n"
        
        result_text += f"Data Points: {forecast['data_points']}\n"
        result_text += f"Forecast Periods: {forecast['forecast_periods']}\n"
        result_text += f"Methods Used: {', '.join(forecast['methods_used'])}\n\n"
        
        for method, data in forecast['forecasts'].items():
            if 'error' in data:
                result_text += f"{method.upper()} FORECAST:\n"
                result_text += f"  Error: {data['error']}\n\n"
                continue
                
            result_text += f"{method.upper()} FORECAST:\n"
            
            if 'quantities' in data:
                result_text += f"  Quantity Forecast (next {len(data['quantities'])} periods):\n"
                for i, qty in enumerate(data['quantities'][:6]):  # Show first 6
                    result_text += f"    Period {i+1}: {qty:.2f}\n"
                    
            if 'amounts' in data:
                result_text += f"  Amount Forecast (next {len(data['amounts'])} periods):\n"
                for i, amt in enumerate(data['amounts'][:6]):  # Show first 6
                    result_text += f"    Period {i+1}: ${amt:.2f}\n"
                    
            if 'r_squared_qty' in data:
                result_text += f"  R-squared (Quantity): {data['r_squared_qty']:.3f}\n"
            if 'r_squared_amt' in data:
                result_text += f"  R-squared (Amount): {data['r_squared_amt']:.3f}\n"
                
            result_text += "\n"
        
        self.forecast_text.insert(1.0, result_text)
        
    def analyze_vendor(self):
        """Analyze vendor performance"""
        if self.sales_data is None:
            messagebox.showerror("Error", "Please load data first.")
            return
            
        vendor = self.vendor_analysis_var.get()
        if not vendor:
            messagebox.showerror("Error", "Please select a vendor.")
            return
            
        try:
            # Analyze vendor
            analysis = self.fe.analyze_vendor_performance(self.sales_data, vendor)
            
            if 'error' in analysis:
                messagebox.showerror("Error", analysis['error'])
                return
                
            # Display results
            self.display_vendor_results(analysis)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error analyzing vendor: {e}")
            
    def display_vendor_results(self, analysis):
        """Display vendor analysis results"""
        self.vendor_text.delete(1.0, tk.END)
        
        result_text = f"Vendor Analysis: {analysis['vendor']}\n"
        result_text += "=" * 50 + "\n\n"
        
        result_text += f"Total Sales: ${analysis['total_sales']:,.2f}\n"
        result_text += f"Total Quantity: {analysis['total_quantity']:,.0f}\n"
        result_text += f"Unique Items: {analysis['unique_items']:,}\n"
        result_text += f"Data Points: {analysis['data_points']:,}\n\n"
        
        if 'growth_analysis' in analysis and 'error' not in analysis['growth_analysis']:
            growth = analysis['growth_analysis']
            result_text += f"Growth Analysis:\n"
            result_text += f"  Average Quantity Growth Rate: {growth['avg_qty_growth_rate']:.1f}%\n"
            result_text += f"  Average Amount Growth Rate: {growth['avg_amt_growth_rate']:.1f}%\n"
            result_text += f"  Growth Volatility: {growth['growth_volatility']:.2f}\n"
            result_text += f"  Positive Growth Months: {growth['positive_growth_months']}\n"
            result_text += f"  Total Growth Months: {growth['total_growth_months']}\n\n"
        
        if 'top_items' in analysis:
            result_text += f"Top Performing Items:\n"
            for i, (item, data) in enumerate(list(analysis['top_items'].items())[:10]):
                result_text += f"  {i+1}. {item}: {data['SalesReceiptLineQuantity']:,.0f} units, ${data['SalesReceiptLineAmount']:,.2f}\n"
        
        self.vendor_text.insert(1.0, result_text)
        
    def generate_recommendations(self):
        """Generate inventory recommendations"""
        if self.sales_data is None or self.inventory_data is None:
            messagebox.showerror("Error", "Please load data first.")
            return
            
        try:
            vendor = self.vendor_analysis_var.get() if self.vendor_analysis_var.get() else None
            
            # Generate recommendations
            recommendations = self.fe.generate_inventory_recommendations(
                self.sales_data, 
                self.inventory_data,
                vendor=vendor
            )
            
            # Clear previous items
            for item in self.inventory_tree.get_children():
                self.inventory_tree.delete(item)
            
            # Add recommendations to treeview
            for rec in recommendations['recommendations'][:100]:  # Limit to first 100
                self.inventory_tree.insert('', 'end', values=(
                    rec['item_name'][:30],  # Truncate long names
                    f"{rec['current_stock']:.0f}",
                    rec['recommendation'].replace('_', ' ').title(),
                    f"{rec['forecasted_demand']:.1f}",
                    f"{rec['reorder_quantity']:.0f}"
                ))
            
            # Show summary
            summary = f"Recommendations Generated!\n\n"
            summary += f"Items Analyzed: {recommendations['total_items_analyzed']}\n"
            summary += f"High Priority: {len(recommendations['high_priority'])}\n"
            summary += f"Medium Priority: {len(recommendations['medium_priority'])}\n"
            summary += f"Low Priority: {len(recommendations['low_priority'])}\n"
            
            messagebox.showinfo("Success", summary)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error generating recommendations: {e}")

def main():
    """Main function to run the GUI"""
    root = tk.Tk()
    app = ForecastingGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main() 