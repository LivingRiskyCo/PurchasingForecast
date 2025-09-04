#!/usr/bin/env python3
"""
Profit Analyzer - Identify high-turnover, high-margin items for purchase order optimization
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import logging
from pathlib import Path
import matplotlib.pyplot as plt
import seaborn as sns

logger = logging.getLogger(__name__)

class ProfitAnalyzer:
    """
    Analyzes items for profit optimization and purchase order recommendations
    """
    
    def __init__(self, data_manager):
        self.dm = data_manager
        self.cache_dir = Path("cache")
        self.cache_dir.mkdir(exist_ok=True)
        
    def analyze_profitable_items(self, sales_data: pd.DataFrame, inventory_data: Dict, 
                                min_turnover_rate: float = 2.0, min_margin: float = 0.15) -> Dict:
        """
        Analyze items for profitability, turnover rate, and ROI potential
        """
        print("🔍 Analyzing profitable items...")
        
        # Calculate item metrics
        item_metrics = self._calculate_item_metrics(sales_data, inventory_data)
        
        # Filter for profitable items
        profitable_items = self._filter_profitable_items(item_metrics, min_turnover_rate, min_margin)
        
        # Calculate ROI projections
        roi_analysis = self._calculate_roi_projections(profitable_items)
        
        # Rank items by profitability score
        ranked_items = self._rank_items_by_profitability(profitable_items)
        
        return {
            "profitable_items": profitable_items,
            "ranked_items": ranked_items,
            "roi_analysis": roi_analysis,
            "summary": self._generate_profit_summary(profitable_items)
        }
    
    def _calculate_item_metrics(self, sales_data: pd.DataFrame, inventory_data: Dict) -> Dict:
        """Calculate comprehensive metrics for each item"""
        print("📊 Calculating item metrics...")
        
        item_metrics = {}
        
        # Group sales by item
        item_sales = sales_data.groupby('SalesReceiptLineItemRefFullName').agg({
            'SalesReceiptLineQuantity': 'sum',
            'SalesReceiptLineAmount': 'sum'
        }).reset_index()
        
        # Calculate metrics for each item
        for _, row in item_sales.iterrows():
            item_name = row['SalesReceiptLineItemRefFullName']
            total_quantity = row['SalesReceiptLineQuantity']
            total_revenue = row['SalesReceiptLineAmount']
            
            # Get inventory data
            inventory_item = inventory_data.get(item_name, {})
            current_stock = inventory_item.get('qty_on_hand', 0)
            purchase_cost = inventory_item.get('purchase_cost', 0)
            average_cost = inventory_item.get('average_cost', 0)
            
            # Calculate metrics
            avg_price = total_revenue / total_quantity if total_quantity > 0 else 0
            cost_per_unit = purchase_cost if purchase_cost > 0 else average_cost
            
            # Calculate margin
            margin_per_unit = avg_price - cost_per_unit
            margin_percentage = (margin_per_unit / avg_price) if avg_price > 0 else 0
            
            # Calculate turnover rate (annual sales / average inventory)
            # Assuming we have 8 years of data, calculate annual average
            annual_quantity = total_quantity / 8  # Average annual sales
            turnover_rate = annual_quantity / current_stock if current_stock > 0 else 0
            
            # Calculate profit potential
            profit_per_unit = margin_per_unit
            annual_profit_potential = annual_quantity * profit_per_unit
            
            # Calculate days of inventory
            days_of_inventory = (current_stock / annual_quantity * 365) if annual_quantity > 0 else 999
            
            # Calculate ROI potential (annual profit / inventory value)
            inventory_value = current_stock * cost_per_unit
            roi_potential = (annual_profit_potential / inventory_value) if inventory_value > 0 else 0
            
            item_metrics[item_name] = {
                'item_name': item_name,
                'total_quantity_sold': total_quantity,
                'total_revenue': total_revenue,
                'current_stock': current_stock,
                'avg_price': avg_price,
                'cost_per_unit': cost_per_unit,
                'margin_per_unit': margin_per_unit,
                'margin_percentage': margin_percentage,
                'turnover_rate': turnover_rate,
                'annual_quantity': annual_quantity,
                'profit_per_unit': profit_per_unit,
                'annual_profit_potential': annual_profit_potential,
                'days_of_inventory': days_of_inventory,
                'inventory_value': inventory_value,
                'roi_potential': roi_potential,
                'profit_score': self._calculate_profit_score(margin_percentage, turnover_rate, roi_potential)
            }
        
        print(f"✅ Calculated metrics for {len(item_metrics)} items")
        return item_metrics
    
    def _filter_profitable_items(self, item_metrics: Dict, min_turnover: float, min_margin: float) -> Dict:
        """Filter items based on profitability criteria"""
        print("🎯 Filtering profitable items...")
        
        profitable_items = {}
        
        for item_name, metrics in item_metrics.items():
            # Skip items with insufficient data
            if metrics['total_quantity_sold'] < 10:  # Minimum sales threshold
                continue
                
            # Check turnover rate
            if metrics['turnover_rate'] < min_turnover:
                continue
                
            # Check margin
            if metrics['margin_percentage'] < min_margin:
                continue
                
            # Check for positive profit potential
            if metrics['profit_per_unit'] <= 0:
                continue
                
            profitable_items[item_name] = metrics
        
        print(f"✅ Found {len(profitable_items)} profitable items")
        return profitable_items
    
    def _calculate_profit_score(self, margin_pct: float, turnover_rate: float, roi_potential: float) -> float:
        """Calculate a composite profit score"""
        # Normalize values and create weighted score
        margin_score = min(margin_pct * 100, 50)  # Cap at 50%
        turnover_score = min(turnover_rate * 10, 30)  # Cap at 30%
        roi_score = min(roi_potential * 100, 20)  # Cap at 20%
        
        return margin_score + turnover_score + roi_score
    
    def _calculate_roi_projections(self, profitable_items: Dict) -> Dict:
        """Calculate ROI projections for different time periods"""
        print("💰 Calculating ROI projections...")
        
        roi_analysis = {
            '3_months': {},
            '6_months': {},
            '9_months': {},
            '12_months': {}
        }
        
        for item_name, metrics in profitable_items.items():
            # Calculate quarterly sales (assuming 8 years of data)
            quarterly_sales = metrics['annual_quantity'] / 4
            
            # Calculate projections for different periods
            periods = {
                '3_months': 0.25,
                '6_months': 0.5,
                '9_months': 0.75,
                '12_months': 1.0
            }
            
            for period, multiplier in periods.items():
                projected_sales = quarterly_sales * multiplier * 4  # Convert to annual rate
                projected_revenue = projected_sales * metrics['avg_price']
                projected_cost = projected_sales * metrics['cost_per_unit']
                projected_profit = projected_revenue - projected_cost
                
                # Calculate ROI
                investment_needed = metrics['inventory_value'] * multiplier
                roi = (projected_profit / investment_needed) if investment_needed > 0 else 0
                
                roi_analysis[period][item_name] = {
                    'projected_sales': projected_sales,
                    'projected_revenue': projected_revenue,
                    'projected_profit': projected_profit,
                    'investment_needed': investment_needed,
                    'roi_percentage': roi * 100,
                    'payback_period_days': (investment_needed / projected_profit * 365) if projected_profit > 0 else 999
                }
        
        return roi_analysis
    
    def _rank_items_by_profitability(self, profitable_items: Dict) -> List[Dict]:
        """Rank items by profitability score"""
        ranked_items = []
        
        for item_name, metrics in profitable_items.items():
            ranked_items.append({
                'item_name': item_name,
                'profit_score': metrics['profit_score'],
                'margin_percentage': metrics['margin_percentage'],
                'turnover_rate': metrics['turnover_rate'],
                'roi_potential': metrics['roi_potential'],
                'annual_profit_potential': metrics['annual_profit_potential'],
                'current_stock': metrics['current_stock'],
                'avg_price': metrics['avg_price'],
                'cost_per_unit': metrics['cost_per_unit']
            })
        
        # Sort by profit score (descending)
        ranked_items.sort(key=lambda x: x['profit_score'], reverse=True)
        
        return ranked_items
    
    def _generate_profit_summary(self, profitable_items: Dict) -> Dict:
        """Generate summary statistics for profitable items"""
        if not profitable_items:
            return {"error": "No profitable items found"}
        
        margins = [item['margin_percentage'] for item in profitable_items.values()]
        turnovers = [item['turnover_rate'] for item in profitable_items.values()]
        profits = [item['annual_profit_potential'] for item in profitable_items.values()]
        rois = [item['roi_potential'] for item in profitable_items.values()]
        
        return {
            "total_profitable_items": len(profitable_items),
            "avg_margin_percentage": np.mean(margins),
            "avg_turnover_rate": np.mean(turnovers),
            "total_annual_profit_potential": sum(profits),
            "avg_roi_potential": np.mean(rois),
            "max_margin": max(margins),
            "max_turnover": max(turnovers),
            "max_roi": max(rois)
        }
    
    def generate_purchase_recommendations(self, profitable_items: Dict, 
                                        budget_limit: float = 100000) -> Dict:
        """Generate purchase order recommendations within budget"""
        print("📋 Generating purchase recommendations...")
        
        recommendations = []
        total_investment = 0
        total_projected_profit = 0
        
        # Sort items by profit score
        sorted_items = sorted(profitable_items.items(), 
                            key=lambda x: x[1]['profit_score'], reverse=True)
        
        for item_name, metrics in sorted_items:
            if total_investment >= budget_limit:
                break
                
            # Calculate optimal order quantity
            optimal_qty = self._calculate_optimal_order_quantity(metrics)
            order_value = optimal_qty * metrics['cost_per_unit']
            
            # Check if we can afford this order
            if total_investment + order_value > budget_limit:
                # Calculate partial order
                remaining_budget = budget_limit - total_investment
                optimal_qty = int(remaining_budget / metrics['cost_per_unit'])
                order_value = optimal_qty * metrics['cost_per_unit']
            
            if optimal_qty <= 0:
                continue
                
            # Calculate projected profit
            projected_profit = optimal_qty * metrics['profit_per_unit']
            
            recommendations.append({
                'item_name': item_name,
                'order_quantity': optimal_qty,
                'unit_cost': metrics['cost_per_unit'],
                'order_value': order_value,
                'projected_profit': projected_profit,
                'roi_percentage': (projected_profit / order_value) * 100 if order_value > 0 else 0,
                'margin_percentage': metrics['margin_percentage'],
                'turnover_rate': metrics['turnover_rate'],
                'profit_score': metrics['profit_score']
            })
            
            total_investment += order_value
            total_projected_profit += projected_profit
        
        return {
            "recommendations": recommendations,
            "total_investment": total_investment,
            "total_projected_profit": total_projected_profit,
            "overall_roi": (total_projected_profit / total_investment) * 100 if total_investment > 0 else 0,
            "budget_utilization": (total_investment / budget_limit) * 100
        }
    
    def _calculate_optimal_order_quantity(self, metrics: Dict) -> int:
        """Calculate optimal order quantity based on turnover and margin"""
        # Base calculation on turnover rate and margin
        base_qty = int(metrics['annual_quantity'] / metrics['turnover_rate'])
        
        # Adjust based on margin (higher margin = higher quantity)
        margin_multiplier = 1 + (metrics['margin_percentage'] - 0.15) * 2  # Boost for high margins
        
        # Adjust based on current stock
        if metrics['current_stock'] > 0:
            stock_ratio = metrics['current_stock'] / metrics['annual_quantity']
            if stock_ratio > 0.5:  # High stock
                margin_multiplier *= 0.5
            elif stock_ratio < 0.1:  # Low stock
                margin_multiplier *= 1.5
        
        optimal_qty = int(base_qty * margin_multiplier)
        
        # Ensure minimum order quantity
        min_order = max(1, int(metrics['annual_quantity'] * 0.1))  # At least 10% of annual sales
        
        return max(optimal_qty, min_order)
    
    def create_profit_visualizations(self, profitable_items: Dict, roi_analysis: Dict):
        """Create visualizations for profit analysis"""
        print("📊 Creating profit visualizations...")
        
        # Create figure with subplots
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))
        
        # 1. Margin vs Turnover Rate scatter plot
        margins = [item['margin_percentage'] for item in profitable_items.values()]
        turnovers = [item['turnover_rate'] for item in profitable_items.values()]
        profit_scores = [item['profit_score'] for item in profitable_items.values()]
        
        scatter = ax1.scatter(turnovers, margins, c=profit_scores, cmap='viridis', alpha=0.7)
        ax1.set_xlabel('Turnover Rate')
        ax1.set_ylabel('Margin Percentage')
        ax1.set_title('Margin vs Turnover Rate (Color = Profit Score)')
        plt.colorbar(scatter, ax=ax1, label='Profit Score')
        
        # 2. Top 10 items by profit score
        top_items = sorted(profitable_items.items(), 
                          key=lambda x: x[1]['profit_score'], reverse=True)[:10]
        item_names = [item[0][:20] for item in top_items]  # Truncate names
        scores = [item[1]['profit_score'] for item in top_items]
        
        ax2.barh(range(len(item_names)), scores, color='skyblue')
        ax2.set_yticks(range(len(item_names)))
        ax2.set_yticklabels(item_names)
        ax2.set_xlabel('Profit Score')
        ax2.set_title('Top 10 Items by Profit Score')
        
        # 3. ROI projections for different periods
        periods = ['3_months', '6_months', '9_months', '12_months']
        avg_rois = []
        
        for period in periods:
            rois = [item['roi_percentage'] for item in roi_analysis[period].values()]
            avg_rois.append(np.mean(rois) if rois else 0)
        
        ax3.bar(periods, avg_rois, color=['red', 'orange', 'yellow', 'green'])
        ax3.set_ylabel('Average ROI (%)')
        ax3.set_title('Average ROI by Time Period')
        ax3.tick_params(axis='x', rotation=45)
        
        # 4. Distribution of profit scores
        ax4.hist(profit_scores, bins=20, color='lightcoral', alpha=0.7, edgecolor='black')
        ax4.set_xlabel('Profit Score')
        ax4.set_ylabel('Number of Items')
        ax4.set_title('Distribution of Profit Scores')
        
        plt.tight_layout()
        return fig

if __name__ == "__main__":
    # Test the profit analyzer
    from data_manager import DataManager
    
    print("🚀 Testing Profit Analyzer")
    print("=" * 60)
    
    # Initialize components
    dm = DataManager()
    pa = ProfitAnalyzer(dm)
    
    excel_file = "../New folder/Gridv95.xlsm"
    
    # Load data
    print("📊 Loading data...")
    sales_data = dm.load_sales_data_by_year_incremental(excel_file, start_year=2018, show_progress=False)
    inventory_data = dm.load_inventory_data_efficient(excel_file)
    
    if len(sales_data) > 0:
        print(f"✅ Loaded {len(sales_data):,} sales records")
        print(f"✅ Loaded {len(inventory_data):,} inventory items")
        
        # Analyze profitable items
        print("\n💰 Analyzing profitable items...")
        analysis = pa.analyze_profitable_items(sales_data, inventory_data, 
                                             min_turnover_rate=2.0, min_margin=0.15)
        
        if 'profitable_items' in analysis:
            profitable_items = analysis['profitable_items']
            print(f"✅ Found {len(profitable_items)} profitable items")
            
            # Show top 10 items
            print("\n🏆 Top 10 Most Profitable Items:")
            print("-" * 80)
            print(f"{'Item Name':<30} {'Margin %':<10} {'Turnover':<10} {'ROI %':<10} {'Profit Score':<12}")
            print("-" * 80)
            
            for i, item in enumerate(analysis['ranked_items'][:10]):
                print(f"{item['item_name'][:29]:<30} {item['margin_percentage']*100:>8.1f}% {item['turnover_rate']:>9.1f} {item['roi_potential']*100:>9.1f}% {item['profit_score']:>11.1f}")
            
            # Generate purchase recommendations
            print(f"\n📋 Purchase Recommendations (Budget: $100,000):")
            recommendations = pa.generate_purchase_recommendations(profitable_items, budget_limit=100000)
            
            print(f"Total Investment: ${recommendations['total_investment']:,.2f}")
            print(f"Projected Profit: ${recommendations['total_projected_profit']:,.2f}")
            print(f"Overall ROI: {recommendations['overall_roi']:.1f}%")
            print(f"Budget Utilization: {recommendations['budget_utilization']:.1f}%")
            
            # Show ROI projections
            print(f"\n📈 ROI Projections:")
            roi_analysis = analysis['roi_analysis']
            for period in ['3_months', '6_months', '9_months', '12_months']:
                avg_roi = np.mean([item['roi_percentage'] for item in roi_analysis[period].values()])
                print(f"{period.replace('_', ' ').title()}: {avg_roi:.1f}% average ROI")
        
        else:
            print("❌ No profitable items found with current criteria")
    
    print("\n🎯 Profit analysis complete!") 