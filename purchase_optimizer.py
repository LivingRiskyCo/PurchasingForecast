#!/usr/bin/env python3
"""
Purchase Order Optimizer - Generate specific purchase recommendations for maximum profit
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

class PurchaseOptimizer:
    """
    Optimizes purchase orders for maximum profit and ROI
    """
    
    def __init__(self, data_manager, profit_analyzer):
        self.dm = data_manager
        self.pa = profit_analyzer
        self.cache_dir = Path("cache")
        self.cache_dir.mkdir(exist_ok=True)
        
    def generate_optimized_purchase_plan(self, sales_data: pd.DataFrame, inventory_data: Dict,
                                       budget: float = 100000, 
                                       min_roi: float = 50.0,
                                       max_items: int = 50) -> Dict:
        """
        Generate optimized purchase plan with specific recommendations
        """
        print(f"🎯 Generating optimized purchase plan (Budget: ${budget:,.2f})")
        
        # Analyze profitable items
        analysis = self.pa.analyze_profitable_items(sales_data, inventory_data, 
                                                   min_turnover_rate=2.0, min_margin=0.15)
        
        if 'profitable_items' not in analysis:
            return {"error": "No profitable items found"}
        
        profitable_items = analysis['profitable_items']
        roi_analysis = analysis['roi_analysis']
        
        # Filter items by minimum ROI
        high_roi_items = {}
        for item_name, metrics in profitable_items.items():
            # Check ROI across different time periods
            avg_roi = np.mean([
                roi_analysis['3_months'][item_name]['roi_percentage'],
                roi_analysis['6_months'][item_name]['roi_percentage'],
                roi_analysis['9_months'][item_name]['roi_percentage'],
                roi_analysis['12_months'][item_name]['roi_percentage']
            ])
            
            if avg_roi >= min_roi:
                high_roi_items[item_name] = {**metrics, 'avg_roi': avg_roi}
        
        print(f"✅ Found {len(high_roi_items)} items with ROI >= {min_roi}%")
        
        # Generate purchase recommendations
        recommendations = self._generate_detailed_recommendations(high_roi_items, budget, max_items)
        
        # Calculate portfolio analysis
        portfolio_analysis = self._analyze_portfolio_performance(recommendations, roi_analysis)
        
        return {
            "recommendations": recommendations,
            "portfolio_analysis": portfolio_analysis,
            "summary": self._generate_purchase_summary(recommendations, budget)
        }
    
    def _generate_detailed_recommendations(self, profitable_items: Dict, budget: float, max_items: int) -> List[Dict]:
        """Generate detailed purchase recommendations"""
        recommendations = []
        remaining_budget = budget
        
        # Sort items by profit score
        sorted_items = sorted(profitable_items.items(), 
                            key=lambda x: x[1]['profit_score'], reverse=True)
        
        for item_name, metrics in sorted_items[:max_items]:
            if remaining_budget <= 0:
                break
                
            # Calculate optimal order quantity
            optimal_qty = self._calculate_optimal_order_quantity(metrics, remaining_budget)
            
            if optimal_qty <= 0:
                continue
                
            order_value = optimal_qty * metrics['cost_per_unit']
            projected_profit = optimal_qty * metrics['profit_per_unit']
            
            # Calculate ROI for different time periods
            roi_3m = self._calculate_item_roi(metrics, 0.25)
            roi_6m = self._calculate_item_roi(metrics, 0.5)
            roi_9m = self._calculate_item_roi(metrics, 0.75)
            roi_12m = self._calculate_item_roi(metrics, 1.0)
            
            # Calculate payback period
            payback_days = (order_value / projected_profit * 365) if projected_profit > 0 else 999
            
            recommendation = {
                'item_name': item_name,
                'order_quantity': optimal_qty,
                'unit_cost': metrics['cost_per_unit'],
                'unit_price': metrics['avg_price'],
                'order_value': order_value,
                'projected_profit': projected_profit,
                'margin_percentage': metrics['margin_percentage'] * 100,
                'turnover_rate': metrics['turnover_rate'],
                'profit_score': metrics['profit_score'],
                'roi_3_months': roi_3m,
                'roi_6_months': roi_6m,
                'roi_9_months': roi_9m,
                'roi_12_months': roi_12m,
                'avg_roi': metrics['avg_roi'],
                'payback_days': payback_days,
                'current_stock': metrics['current_stock'],
                'annual_quantity': metrics['annual_quantity']
            }
            
            recommendations.append(recommendation)
            remaining_budget -= order_value
        
        return recommendations
    
    def _calculate_item_roi(self, metrics: Dict, time_multiplier: float) -> float:
        """Calculate ROI for a specific time period"""
        # Calculate projected sales for the period
        quarterly_sales = metrics['annual_quantity'] / 4
        projected_sales = quarterly_sales * time_multiplier * 4  # Convert to annual rate
        
        # Calculate projected profit
        projected_revenue = projected_sales * metrics['avg_price']
        projected_cost = projected_sales * metrics['cost_per_unit']
        projected_profit = projected_revenue - projected_cost
        
        # Calculate investment needed
        investment_needed = metrics['inventory_value'] * time_multiplier
        
        # Calculate ROI
        roi = (projected_profit / investment_needed) * 100 if investment_needed > 0 else 0
        
        return roi
    
    def _calculate_optimal_order_quantity(self, metrics: Dict, remaining_budget: float) -> int:
        """Calculate optimal order quantity based on multiple factors"""
        # Base calculation on turnover rate and margin
        base_qty = int(metrics['annual_quantity'] / metrics['turnover_rate'])
        
        # Adjust based on margin (higher margin = higher quantity)
        margin_multiplier = 1 + (metrics['margin_percentage'] - 0.15) * 3  # Boost for high margins
        
        # Adjust based on current stock
        if metrics['current_stock'] > 0:
            stock_ratio = metrics['current_stock'] / metrics['annual_quantity']
            if stock_ratio > 0.5:  # High stock
                margin_multiplier *= 0.3
            elif stock_ratio < 0.1:  # Low stock
                margin_multiplier *= 2.0
        
        # Adjust based on ROI (higher ROI = higher quantity)
        roi_multiplier = 1 + (metrics['avg_roi'] / 100) * 0.5
        
        optimal_qty = int(base_qty * margin_multiplier * roi_multiplier)
        
        # Ensure minimum order quantity
        min_order = max(1, int(metrics['annual_quantity'] * 0.15))  # At least 15% of annual sales
        
        # Ensure maximum order quantity based on budget
        max_order_by_budget = int(remaining_budget / metrics['cost_per_unit'])
        
        optimal_qty = max(min_order, min(optimal_qty, max_order_by_budget))
        
        return optimal_qty
    
    def _analyze_portfolio_performance(self, recommendations: List[Dict], roi_analysis: Dict) -> Dict:
        """Analyze overall portfolio performance"""
        if not recommendations:
            return {"error": "No recommendations to analyze"}
        
        total_investment = sum(rec['order_value'] for rec in recommendations)
        total_projected_profit = sum(rec['projected_profit'] for rec in recommendations)
        
        # Calculate weighted average metrics
        weighted_roi_3m = np.average([rec['roi_3_months'] for rec in recommendations], 
                                    weights=[rec['order_value'] for rec in recommendations])
        weighted_roi_6m = np.average([rec['roi_6_months'] for rec in recommendations], 
                                    weights=[rec['order_value'] for rec in recommendations])
        weighted_roi_9m = np.average([rec['roi_9_months'] for rec in recommendations], 
                                    weights=[rec['order_value'] for rec in recommendations])
        weighted_roi_12m = np.average([rec['roi_12_months'] for rec in recommendations], 
                                     weights=[rec['order_value'] for rec in recommendations])
        
        # Calculate risk metrics
        roi_std = np.std([rec['avg_roi'] for rec in recommendations])
        margin_std = np.std([rec['margin_percentage'] for rec in recommendations])
        
        return {
            "total_investment": total_investment,
            "total_projected_profit": total_projected_profit,
            "overall_roi": (total_projected_profit / total_investment) * 100 if total_investment > 0 else 0,
            "weighted_roi_3m": weighted_roi_3m,
            "weighted_roi_6m": weighted_roi_6m,
            "weighted_roi_9m": weighted_roi_9m,
            "weighted_roi_12m": weighted_roi_12m,
            "roi_volatility": roi_std,
            "margin_volatility": margin_std,
            "avg_payback_days": np.mean([rec['payback_days'] for rec in recommendations]),
            "fastest_payback": min([rec['payback_days'] for rec in recommendations]),
            "slowest_payback": max([rec['payback_days'] for rec in recommendations])
        }
    
    def _generate_purchase_summary(self, recommendations: List[Dict], budget: float) -> Dict:
        """Generate summary of purchase recommendations"""
        if not recommendations:
            return {"error": "No recommendations generated"}
        
        total_investment = sum(rec['order_value'] for rec in recommendations)
        total_projected_profit = sum(rec['projected_profit'] for rec in recommendations)
        
        # Categorize by ROI levels
        high_roi_items = [rec for rec in recommendations if rec['avg_roi'] >= 200]
        medium_roi_items = [rec for rec in recommendations if 100 <= rec['avg_roi'] < 200]
        low_roi_items = [rec for rec in recommendations if rec['avg_roi'] < 100]
        
        # Categorize by payback period
        fast_payback = [rec for rec in recommendations if rec['payback_days'] <= 30]
        medium_payback = [rec for rec in recommendations if 30 < rec['payback_days'] <= 90]
        slow_payback = [rec for rec in recommendations if rec['payback_days'] > 90]
        
        return {
            "total_items": len(recommendations),
            "total_investment": total_investment,
            "total_projected_profit": total_projected_profit,
            "overall_roi": (total_projected_profit / total_investment) * 100 if total_investment > 0 else 0,
            "budget_utilization": (total_investment / budget) * 100,
            "high_roi_items": len(high_roi_items),
            "medium_roi_items": len(medium_roi_items),
            "low_roi_items": len(low_roi_items),
            "fast_payback_items": len(fast_payback),
            "medium_payback_items": len(medium_payback),
            "slow_payback_items": len(slow_payback),
            "avg_margin": np.mean([rec['margin_percentage'] for rec in recommendations]),
            "avg_turnover": np.mean([rec['turnover_rate'] for rec in recommendations])
        }
    
    def create_purchase_visualizations(self, recommendations: List[Dict], portfolio_analysis: Dict):
        """Create visualizations for purchase analysis"""
        print("📊 Creating purchase visualizations...")
        
        # Create figure with subplots
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))
        
        # 1. Investment allocation by item
        item_names = [rec['item_name'][:20] for rec in recommendations[:10]]  # Top 10
        investments = [rec['order_value'] for rec in recommendations[:10]]
        
        ax1.barh(range(len(item_names)), investments, color='lightblue')
        ax1.set_yticks(range(len(item_names)))
        ax1.set_yticklabels(item_names)
        ax1.set_xlabel('Investment Amount ($)')
        ax1.set_title('Investment Allocation (Top 10 Items)')
        
        # 2. ROI by time period
        periods = ['3 Months', '6 Months', '9 Months', '12 Months']
        rois = [
            portfolio_analysis['weighted_roi_3m'],
            portfolio_analysis['weighted_roi_6m'],
            portfolio_analysis['weighted_roi_9m'],
            portfolio_analysis['weighted_roi_12m']
        ]
        
        ax2.bar(periods, rois, color=['red', 'orange', 'yellow', 'green'])
        ax2.set_ylabel('Weighted Average ROI (%)')
        ax2.set_title('Portfolio ROI by Time Period')
        ax2.tick_params(axis='x', rotation=45)
        
        # 3. Margin vs ROI scatter plot
        margins = [rec['margin_percentage'] for rec in recommendations]
        rois = [rec['avg_roi'] for rec in recommendations]
        investments = [rec['order_value'] for rec in recommendations]
        
        scatter = ax3.scatter(margins, rois, c=investments, cmap='viridis', alpha=0.7, s=50)
        ax3.set_xlabel('Margin Percentage (%)')
        ax3.set_ylabel('Average ROI (%)')
        ax3.set_title('Margin vs ROI (Size = Investment)')
        plt.colorbar(scatter, ax=ax3, label='Investment ($)')
        
        # 4. Payback period distribution
        payback_days = [rec['payback_days'] for rec in recommendations]
        ax4.hist(payback_days, bins=15, color='lightcoral', alpha=0.7, edgecolor='black')
        ax4.set_xlabel('Payback Period (Days)')
        ax4.set_ylabel('Number of Items')
        ax4.set_title('Distribution of Payback Periods')
        
        plt.tight_layout()
        return fig
    
    def export_purchase_plan(self, recommendations: List[Dict], portfolio_analysis: Dict, 
                           filename: str = "purchase_plan.xlsx"):
        """Export purchase plan to Excel"""
        print(f"📄 Exporting purchase plan to {filename}...")
        
        # Create DataFrame for recommendations
        df_recommendations = pd.DataFrame(recommendations)
        
        # Create DataFrame for portfolio analysis
        df_portfolio = pd.DataFrame([portfolio_analysis])
        
        # Export to Excel
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            df_recommendations.to_excel(writer, sheet_name='Purchase Recommendations', index=False)
            df_portfolio.to_excel(writer, sheet_name='Portfolio Analysis', index=False)
            
            # Create summary sheet
            summary_data = {
                'Metric': [
                    'Total Items',
                    'Total Investment',
                    'Total Projected Profit',
                    'Overall ROI (%)',
                    'Weighted ROI 3M (%)',
                    'Weighted ROI 6M (%)',
                    'Weighted ROI 9M (%)',
                    'Weighted ROI 12M (%)',
                    'Average Payback (Days)',
                    'Fastest Payback (Days)',
                    'Slowest Payback (Days)'
                ],
                'Value': [
                    len(recommendations),
                    portfolio_analysis['total_investment'],
                    portfolio_analysis['total_projected_profit'],
                    portfolio_analysis['overall_roi'],
                    portfolio_analysis['weighted_roi_3m'],
                    portfolio_analysis['weighted_roi_6m'],
                    portfolio_analysis['weighted_roi_9m'],
                    portfolio_analysis['weighted_roi_12m'],
                    portfolio_analysis['avg_payback_days'],
                    portfolio_analysis['fastest_payback'],
                    portfolio_analysis['slowest_payback']
                ]
            }
            df_summary = pd.DataFrame(summary_data)
            df_summary.to_excel(writer, sheet_name='Summary', index=False)
        
        print(f"✅ Purchase plan exported to {filename}")

if __name__ == "__main__":
    # Test the purchase optimizer
    from data_manager import DataManager
    from profit_analyzer import ProfitAnalyzer
    
    print("🚀 Testing Purchase Optimizer")
    print("=" * 60)
    
    # Initialize components
    dm = DataManager()
    pa = ProfitAnalyzer(dm)
    po = PurchaseOptimizer(dm, pa)
    
    excel_file = "../New folder/Gridv95.xlsm"
    
    # Load data
    print("📊 Loading data...")
    sales_data = dm.load_sales_data_by_year_incremental(excel_file, start_year=2018, show_progress=False)
    inventory_data = dm.load_inventory_data_efficient(excel_file)
    
    if len(sales_data) > 0:
        print(f"✅ Loaded {len(sales_data):,} sales records")
        print(f"✅ Loaded {len(inventory_data):,} inventory items")
        
        # Generate optimized purchase plan
        print("\n🎯 Generating optimized purchase plan...")
        plan = po.generate_optimized_purchase_plan(sales_data, inventory_data, 
                                                 budget=100000, min_roi=50.0, max_items=30)
        
        if 'recommendations' in plan:
            recommendations = plan['recommendations']
            portfolio_analysis = plan['portfolio_analysis']
            summary = plan['summary']
            
            print(f"\n📋 Purchase Plan Summary:")
            print(f"Total Items: {summary['total_items']}")
            print(f"Total Investment: ${summary['total_investment']:,.2f}")
            print(f"Total Projected Profit: ${summary['total_projected_profit']:,.2f}")
            print(f"Overall ROI: {summary['overall_roi']:.1f}%")
            print(f"Budget Utilization: {summary['budget_utilization']:.1f}%")
            
            print(f"\n🏆 Top 10 Purchase Recommendations:")
            print("-" * 120)
            print(f"{'Item Name':<25} {'Qty':<6} {'Cost':<8} {'Value':<10} {'Profit':<10} {'ROI %':<8} {'Payback':<8}")
            print("-" * 120)
            
            for i, rec in enumerate(recommendations[:10]):
                print(f"{rec['item_name'][:24]:<25} {rec['order_quantity']:>5} ${rec['unit_cost']:>7.2f} ${rec['order_value']:>9,.0f} ${rec['projected_profit']:>9,.0f} {rec['avg_roi']:>7.1f}% {rec['payback_days']:>7.0f}d")
            
            print(f"\n📈 Portfolio Performance:")
            print(f"3-Month ROI: {portfolio_analysis['weighted_roi_3m']:.1f}%")
            print(f"6-Month ROI: {portfolio_analysis['weighted_roi_6m']:.1f}%")
            print(f"9-Month ROI: {portfolio_analysis['weighted_roi_9m']:.1f}%")
            print(f"12-Month ROI: {portfolio_analysis['weighted_roi_12m']:.1f}%")
            print(f"Average Payback: {portfolio_analysis['avg_payback_days']:.0f} days")
            print(f"Fastest Payback: {portfolio_analysis['fastest_payback']:.0f} days")
            
            # Export to Excel
            po.export_purchase_plan(recommendations, portfolio_analysis, "optimized_purchase_plan.xlsx")
        
        else:
            print("❌ No purchase plan generated")
    
    print("\n🎯 Purchase optimization complete!") 