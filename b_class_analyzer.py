#!/usr/bin/env python3
"""
B-Class Item Analyzer - Focus on medium-value, medium-priority items for profit optimization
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

class BClassAnalyzer:
    """
    Analyzes B-class items for profit optimization
    """
    
    def __init__(self, data_manager, profit_analyzer):
        self.dm = data_manager
        self.pa = profit_analyzer
        self.cache_dir = Path("cache")
        self.cache_dir.mkdir(exist_ok=True)
        
    def analyze_b_class_items(self, sales_data: pd.DataFrame, inventory_data: Dict,
                             min_value: float = 25.0, max_value: float = 100.0,
                             min_annual_revenue: float = 1000.0, max_annual_revenue: float = 5000.0) -> Dict:
        """
        Analyze B-class items (medium-value, medium-revenue items)
        """
        print("🔍 Analyzing B-Class Items...")
        
        # Calculate item metrics
        item_metrics = self._calculate_b_class_metrics(sales_data, inventory_data)
        
        # Filter for B-class items
        b_class_items = self._filter_b_class_items(item_metrics, min_value, max_value, 
                                                 min_annual_revenue, max_annual_revenue)
        
        # Calculate ROI projections
        roi_analysis = self._calculate_b_class_roi_projections(b_class_items)
        
        # Rank items by B-class profitability score
        ranked_items = self._rank_b_class_items(b_class_items)
        
        return {
            "b_class_items": b_class_items,
            "ranked_items": ranked_items,
            "roi_analysis": roi_analysis,
            "summary": self._generate_b_class_summary(b_class_items)
        }
    
    def _calculate_b_class_metrics(self, sales_data: pd.DataFrame, inventory_data: Dict) -> Dict:
        """Calculate comprehensive metrics for B-class items"""
        print("📊 Calculating B-class item metrics...")
        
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
            
            # Calculate annual metrics (assuming 8 years of data)
            annual_quantity = total_quantity / 8
            annual_revenue = total_revenue / 8
            annual_profit = annual_revenue - (annual_quantity * cost_per_unit)
            
            # Calculate turnover rate
            turnover_rate = annual_quantity / current_stock if current_stock > 0 else 0
            
            # Calculate inventory value
            inventory_value = current_stock * cost_per_unit
            
            # Calculate ROI potential
            roi_potential = (annual_profit / inventory_value) if inventory_value > 0 else 0
            
            # Calculate B-class score (weighted by value and revenue)
            b_class_score = self._calculate_b_class_score(
                annual_revenue, margin_percentage, turnover_rate, roi_potential, avg_price
            )
            
            item_metrics[item_name] = {
                'item_name': item_name,
                'total_quantity_sold': total_quantity,
                'total_revenue': total_revenue,
                'current_stock': current_stock,
                'avg_price': avg_price,
                'cost_per_unit': cost_per_unit,
                'margin_per_unit': margin_per_unit,
                'margin_percentage': margin_percentage,
                'annual_quantity': annual_quantity,
                'annual_revenue': annual_revenue,
                'annual_profit': annual_profit,
                'turnover_rate': turnover_rate,
                'inventory_value': inventory_value,
                'roi_potential': roi_potential,
                'b_class_score': b_class_score,
                'profit_per_unit': margin_per_unit
            }
        
        print(f"✅ Calculated metrics for {len(item_metrics)} items")
        return item_metrics
    
    def _calculate_b_class_score(self, annual_revenue: float, margin_pct: float, 
                               turnover_rate: float, roi_potential: float, avg_price: float) -> float:
        """Calculate B-class score based on value and profitability"""
        # Revenue score (35% weight)
        revenue_score = min(annual_revenue / 5000, 35)  # Cap at 35 points for $5k+ revenue
        
        # Margin score (30% weight)
        margin_score = min(margin_pct * 100, 30)  # Cap at 30 points for 30%+ margin
        
        # Turnover score (25% weight)
        turnover_score = min(turnover_rate * 3, 25)  # Cap at 25 points for 8x+ turnover
        
        # ROI score (10% weight)
        roi_score = min(roi_potential * 100, 10)  # Cap at 10 points for 10%+ ROI
        
        return revenue_score + margin_score + turnover_score + roi_score
    
    def _filter_b_class_items(self, item_metrics: Dict, min_value: float, max_value: float,
                             min_annual_revenue: float, max_annual_revenue: float) -> Dict:
        """Filter items based on B-class criteria"""
        print("🎯 Filtering B-class items...")
        
        b_class_items = {}
        
        for item_name, metrics in item_metrics.items():
            # Skip items with insufficient data
            if metrics['total_quantity_sold'] < 10:  # Minimum sales threshold
                continue
                
            # Check annual revenue range (B-class)
            if metrics['annual_revenue'] < min_annual_revenue or metrics['annual_revenue'] > max_annual_revenue:
                continue
                
            # Check average price range (B-class)
            if metrics['avg_price'] < min_value or metrics['avg_price'] > max_value:
                continue
                
            # Check for positive profit potential
            if metrics['profit_per_unit'] <= 0:
                continue
                
            # Check for reasonable margin (at least 8%)
            if metrics['margin_percentage'] < 0.08:
                continue
                
            b_class_items[item_name] = metrics
        
        print(f"✅ Found {len(b_class_items)} B-class items")
        return b_class_items
    
    def _calculate_b_class_roi_projections(self, b_class_items: Dict) -> Dict:
        """Calculate ROI projections for B-class items"""
        print("💰 Calculating B-class ROI projections...")
        
        roi_analysis = {
            '3_months': {},
            '6_months': {},
            '9_months': {},
            '12_months': {}
        }
        
        for item_name, metrics in b_class_items.items():
            # Calculate quarterly sales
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
    
    def _rank_b_class_items(self, b_class_items: Dict) -> List[Dict]:
        """Rank B-class items by profitability score"""
        ranked_items = []
        
        for item_name, metrics in b_class_items.items():
            ranked_items.append({
                'item_name': item_name,
                'b_class_score': metrics['b_class_score'],
                'annual_revenue': metrics['annual_revenue'],
                'margin_percentage': metrics['margin_percentage'],
                'turnover_rate': metrics['turnover_rate'],
                'roi_potential': metrics['roi_potential'],
                'avg_price': metrics['avg_price'],
                'cost_per_unit': metrics['cost_per_unit'],
                'annual_profit': metrics['annual_profit'],
                'current_stock': metrics['current_stock'],
                'inventory_value': metrics['inventory_value']
            })
        
        # Sort by B-class score (descending)
        ranked_items.sort(key=lambda x: x['b_class_score'], reverse=True)
        
        return ranked_items
    
    def _generate_b_class_summary(self, b_class_items: Dict) -> Dict:
        """Generate summary statistics for B-class items"""
        if not b_class_items:
            return {"error": "No B-class items found"}
        
        revenues = [item['annual_revenue'] for item in b_class_items.values()]
        margins = [item['margin_percentage'] for item in b_class_items.values()]
        turnovers = [item['turnover_rate'] for item in b_class_items.values()]
        profits = [item['annual_profit'] for item in b_class_items.values()]
        rois = [item['roi_potential'] for item in b_class_items.values()]
        prices = [item['avg_price'] for item in b_class_items.values()]
        
        return {
            "total_b_class_items": len(b_class_items),
            "total_annual_revenue": sum(revenues),
            "total_annual_profit": sum(profits),
            "avg_annual_revenue": np.mean(revenues),
            "avg_margin_percentage": np.mean(margins),
            "avg_turnover_rate": np.mean(turnovers),
            "avg_roi_potential": np.mean(rois),
            "avg_price": np.mean(prices),
            "max_revenue": max(revenues),
            "max_margin": max(margins),
            "max_turnover": max(turnovers),
            "max_roi": max(rois),
            "max_price": max(prices)
        }
    
    def generate_b_class_purchase_plan(self, b_class_items: Dict, 
                                     budget: float = 100000, max_items: int = 30) -> Dict:
        """Generate purchase plan for B-class items"""
        print(f"📋 Generating B-class purchase plan (Budget: ${budget:,.2f})")
        
        recommendations = []
        remaining_budget = budget
        
        # Sort items by B-class score
        sorted_items = sorted(b_class_items.items(), 
                            key=lambda x: x[1]['b_class_score'], reverse=True)
        
        for item_name, metrics in sorted_items[:max_items]:
            if remaining_budget <= 0:
                break
                
            # Calculate optimal order quantity for B-class items
            optimal_qty = self._calculate_b_class_order_quantity(metrics, remaining_budget)
            
            if optimal_qty <= 0:
                continue
                
            order_value = optimal_qty * metrics['cost_per_unit']
            projected_profit = optimal_qty * metrics['profit_per_unit']
            
            # Calculate ROI for different time periods
            roi_3m = self._calculate_b_class_roi(metrics, 0.25)
            roi_6m = self._calculate_b_class_roi(metrics, 0.5)
            roi_9m = self._calculate_b_class_roi(metrics, 0.75)
            roi_12m = self._calculate_b_class_roi(metrics, 1.0)
            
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
                'b_class_score': metrics['b_class_score'],
                'annual_revenue': metrics['annual_revenue'],
                'roi_3_months': roi_3m,
                'roi_6_months': roi_6m,
                'roi_9_months': roi_9m,
                'roi_12_months': roi_12m,
                'avg_roi': np.mean([roi_3m, roi_6m, roi_9m, roi_12m]),
                'payback_days': payback_days,
                'current_stock': metrics['current_stock'],
                'inventory_value': metrics['inventory_value']
            }
            
            recommendations.append(recommendation)
            remaining_budget -= order_value
        
        return {
            "recommendations": recommendations,
            "total_investment": sum(rec['order_value'] for rec in recommendations),
            "total_projected_profit": sum(rec['projected_profit'] for rec in recommendations),
            "overall_roi": (sum(rec['projected_profit'] for rec in recommendations) / 
                           sum(rec['order_value'] for rec in recommendations)) * 100 if recommendations else 0,
            "budget_utilization": ((budget - remaining_budget) / budget) * 100
        }
    
    def _calculate_b_class_roi(self, metrics: Dict, time_multiplier: float) -> float:
        """Calculate ROI for B-class items over specific time period"""
        quarterly_sales = metrics['annual_quantity'] / 4
        projected_sales = quarterly_sales * time_multiplier * 4
        
        projected_revenue = projected_sales * metrics['avg_price']
        projected_cost = projected_sales * metrics['cost_per_unit']
        projected_profit = projected_revenue - projected_cost
        
        investment_needed = metrics['inventory_value'] * time_multiplier
        roi = (projected_profit / investment_needed) * 100 if investment_needed > 0 else 0
        
        return roi
    
    def _calculate_b_class_order_quantity(self, metrics: Dict, remaining_budget: float) -> int:
        """Calculate optimal order quantity for B-class items"""
        # Handle division by zero for turnover rate
        if metrics['turnover_rate'] <= 0:
            # Use annual quantity as base if no turnover data
            base_qty = int(metrics['annual_quantity'] * 0.6)  # 60% of annual sales
        else:
            # Base calculation on turnover rate and margin
            base_qty = int(metrics['annual_quantity'] / metrics['turnover_rate'])
        
        # Adjust based on margin (higher margin = higher quantity)
        margin_multiplier = 1 + (metrics['margin_percentage'] - 0.10) * 1.5
        
        # Adjust based on B-class score (higher score = higher quantity)
        score_multiplier = 1 + (metrics['b_class_score'] / 100) * 0.3
        
        # Adjust based on current stock
        if metrics['current_stock'] > 0:
            stock_ratio = metrics['current_stock'] / metrics['annual_quantity']
            if stock_ratio > 0.5:  # High stock
                margin_multiplier *= 0.4
            elif stock_ratio < 0.1:  # Low stock
                margin_multiplier *= 1.3
        
        optimal_qty = int(base_qty * margin_multiplier * score_multiplier)
        
        # Ensure minimum order quantity for B-class items
        min_order = max(1, int(metrics['annual_quantity'] * 0.15))  # At least 15% of annual sales
        
        # Ensure maximum order quantity based on budget
        if metrics['cost_per_unit'] > 0:
            max_order_by_budget = int(remaining_budget / metrics['cost_per_unit'])
        else:
            max_order_by_budget = 1  # Default to 1 if cost is zero
        
        optimal_qty = max(min_order, min(optimal_qty, max_order_by_budget))
        
        return optimal_qty

if __name__ == "__main__":
    # Test the B-class analyzer
    from data_manager import DataManager
    from profit_analyzer import ProfitAnalyzer
    
    print("🚀 Testing B-Class Item Analyzer")
    print("=" * 60)
    
    # Initialize components
    dm = DataManager()
    pa = ProfitAnalyzer(dm)
    bca = BClassAnalyzer(dm, pa)
    
    excel_file = "../New folder/Gridv95.xlsm"
    
    # Load data
    print("📊 Loading data...")
    sales_data = dm.load_sales_data_by_year_incremental(excel_file, start_year=2018, show_progress=False)
    inventory_data = dm.load_inventory_data_efficient(excel_file)
    
    if len(sales_data) > 0:
        print(f"✅ Loaded {len(sales_data):,} sales records")
        print(f"✅ Loaded {len(inventory_data):,} inventory items")
        
        # Analyze B-class items
        print("\n🏆 Analyzing B-Class Items...")
        analysis = bca.analyze_b_class_items(sales_data, inventory_data, 
                                           min_value=25.0, max_value=100.0,
                                           min_annual_revenue=1000.0, max_annual_revenue=5000.0)
        
        if 'b_class_items' in analysis:
            b_class_items = analysis['b_class_items']
            print(f"✅ Found {len(b_class_items)} B-class items")
            
            # Show top 10 B-class items
            print("\n🏆 Top 10 B-Class Items:")
            print("-" * 100)
            print(f"{'Item Name':<25} {'Revenue':<10} {'Price':<8} {'Margin %':<10} {'Score':<8}")
            print("-" * 100)
            
            for i, item in enumerate(analysis['ranked_items'][:10]):
                print(f"{item['item_name'][:24]:<25} ${item['annual_revenue']:>8,.0f} ${item['avg_price']:>6.0f} {item['margin_percentage']*100:>8.1f}% {item['b_class_score']:>7.1f}")
            
            # Generate B-class purchase plan
            print(f"\n📋 B-Class Purchase Plan (Budget: $100,000):")
            plan = bca.generate_b_class_purchase_plan(b_class_items, budget=100000, max_items=25)
            
            print(f"Total Investment: ${plan['total_investment']:,.2f}")
            print(f"Projected Profit: ${plan['total_projected_profit']:,.2f}")
            print(f"Overall ROI: {plan['overall_roi']:.1f}%")
            print(f"Budget Utilization: {plan['budget_utilization']:.1f}%")
            
            print(f"\n🏆 Top 10 B-Class Purchase Recommendations:")
            print("-" * 120)
            print(f"{'Item Name':<25} {'Qty':<6} {'Cost':<8} {'Value':<10} {'Profit':<10} {'ROI %':<8} {'Score':<8}")
            print("-" * 120)
            
            for i, rec in enumerate(plan['recommendations'][:10]):
                print(f"{rec['item_name'][:24]:<25} {rec['order_quantity']:>5} ${rec['unit_cost']:>7.2f} ${rec['order_value']:>9,.0f} ${rec['projected_profit']:>9,.0f} {rec['avg_roi']:>7.1f}% {rec['b_class_score']:>7.1f}")
            
            # Show ROI projections
            print(f"\n📈 B-Class ROI Projections:")
            roi_analysis = analysis['roi_analysis']
            for period in ['3_months', '6_months', '9_months', '12_months']:
                avg_roi = np.mean([item['roi_percentage'] for item in roi_analysis[period].values()])
                print(f"{period.replace('_', ' ').title()}: {avg_roi:.1f}% average ROI")
        
        else:
            print("❌ No B-class items found with current criteria")
    
    print("\n🎯 B-class analysis complete!") 