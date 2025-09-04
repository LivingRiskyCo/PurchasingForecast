#!/usr/bin/env python3
"""
Advanced Analytics Module for Streamline Inventory Planning
Implements high-priority analytics features:
- Inventory turnover analysis
- Carrying cost calculations
- Supplier performance metrics
- Demand variability analysis
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from datetime import datetime, timedelta
import logging
from scipy import stats
from sklearn.metrics import mean_absolute_error, mean_squared_error
import matplotlib.pyplot as plt
import seaborn as sns

logger = logging.getLogger(__name__)

@dataclass
class InventoryTurnoverMetrics:
    """Inventory turnover analysis results"""
    item_name: str
    turnover_rate: float
    days_inventory: float
    avg_inventory: float
    total_sales: float
    cost_of_goods_sold: float
    abc_class: str
    performance_rating: str  # Excellent, Good, Fair, Poor

@dataclass
class CarryingCostAnalysis:
    """Carrying cost calculation results"""
    item_name: str
    avg_inventory_value: float
    carrying_cost_rate: float
    annual_carrying_cost: float
    storage_cost: float
    insurance_cost: float
    opportunity_cost: float
    obsolescence_risk: float
    total_cost_percentage: float
    qty_on_hand: float

@dataclass
class SupplierPerformanceMetrics:
    """Supplier performance analysis results"""
    supplier_name: str
    total_items: int
    avg_lead_time: float
    on_time_delivery_rate: float
    quality_rating: float
    cost_variance: float
    total_spend: float
    performance_score: float
    risk_level: str  # Low, Medium, High

@dataclass
class DemandVariabilityMetrics:
    """Demand variability analysis results"""
    item_name: str
    coefficient_of_variation: float
    demand_std_dev: float
    demand_mean: float
    seasonality_strength: float
    trend_strength: float
    forecast_accuracy: float
    variability_rating: str  # Low, Medium, High, Very High

class AdvancedAnalytics:
    """
    Advanced analytics engine for inventory planning optimization
    """
    
    def __init__(self):
        self.carrying_cost_rate = 0.25  # 25% annual carrying cost rate
        self.storage_cost_rate = 0.05   # 5% storage cost
        self.insurance_cost_rate = 0.02 # 2% insurance cost
        self.opportunity_cost_rate = 0.08  # 8% opportunity cost
        self.obsolescence_rate = 0.10   # 10% obsolescence risk
        
    def analyze_inventory_turnover(self, sales_data: pd.DataFrame, 
                                 inventory_data: Dict, 
                                 abc_classification: Dict) -> List[InventoryTurnoverMetrics]:
        """
        Analyze inventory turnover for all items
        """
        logger.info("Analyzing inventory turnover...")
        print(f"DEBUG: Analyzing turnover for {len(inventory_data)} items")
        print(f"DEBUG: Sales data shape: {sales_data.shape}")
        print(f"DEBUG: Sales data columns: {list(sales_data.columns)}")
        
        results = []
        
        for item_name, item_data in inventory_data.items():
            try:
                # Get sales data for this item
                item_sales = self._get_item_sales(sales_data, item_name)
                
                if len(item_sales) == 0:
                    continue
                
                # Calculate key metrics
                total_sales = len(item_sales)
                
                # Get amount column
                amount_col = None
                for col in ['amount', 'total', 'revenue', 'SalesReceiptLineAmount']:
                    if col in item_sales.columns:
                        amount_col = col
                        break
                
                total_revenue = item_sales[amount_col].sum() if amount_col else 0
                
                # Calculate average inventory (simplified - using current inventory)
                avg_inventory = item_data.get('qty_on_hand', 0)
                
                # Calculate cost of goods sold (simplified)
                cost_of_goods_sold = total_sales * item_data.get('purchase_cost', 0)
                
                # Calculate turnover rate
                if avg_inventory > 0:
                    turnover_rate = cost_of_goods_sold / avg_inventory
                    days_inventory = 365 / turnover_rate if turnover_rate > 0 else 999
                else:
                    turnover_rate = 0
                    days_inventory = 999
                
                # Determine performance rating
                abc_class = abc_classification.get(item_name, 'C')
                performance_rating = self._rate_turnover_performance(turnover_rate, abc_class)
                
                results.append(InventoryTurnoverMetrics(
                    item_name=item_name,
                    turnover_rate=turnover_rate,
                    days_inventory=days_inventory,
                    avg_inventory=avg_inventory,
                    total_sales=total_sales,
                    cost_of_goods_sold=cost_of_goods_sold,
                    abc_class=abc_class,
                    performance_rating=performance_rating
                ))
                
            except Exception as e:
                logger.error(f"Error analyzing turnover for {item_name}: {e}")
                continue
        
        return results
    
    def calculate_carrying_costs(self, inventory_data: Dict, 
                               turnover_metrics: List[InventoryTurnoverMetrics]) -> List[CarryingCostAnalysis]:
        """
        Calculate carrying costs for all inventory items
        """
        logger.info("Calculating carrying costs...")
        
        results = []
        
        for item_name, item_data in inventory_data.items():
            try:
                # Find corresponding turnover metrics
                turnover_metric = next((tm for tm in turnover_metrics if tm.item_name == item_name), None)
                
                if turnover_metric is None:
                    continue
                
                # Calculate average inventory value
                avg_inventory_value = turnover_metric.avg_inventory * item_data.get('purchase_cost', 0)
                
                # Calculate individual cost components
                storage_cost = avg_inventory_value * self.storage_cost_rate
                insurance_cost = avg_inventory_value * self.insurance_cost_rate
                opportunity_cost = avg_inventory_value * self.opportunity_cost_rate
                
                # Calculate obsolescence risk based on turnover
                obsolescence_risk = avg_inventory_value * self.obsolescence_rate * (1 - min(turnover_metric.turnover_rate / 12, 1))
                
                # Total carrying cost
                annual_carrying_cost = storage_cost + insurance_cost + opportunity_cost + obsolescence_risk
                
                # Calculate total cost percentage
                total_cost_percentage = (annual_carrying_cost / avg_inventory_value * 100) if avg_inventory_value > 0 else 0
                
                results.append(CarryingCostAnalysis(
                    item_name=item_name,
                    avg_inventory_value=avg_inventory_value,
                    carrying_cost_rate=self.carrying_cost_rate,
                    annual_carrying_cost=annual_carrying_cost,
                    storage_cost=storage_cost,
                    insurance_cost=insurance_cost,
                    opportunity_cost=opportunity_cost,
                    obsolescence_risk=obsolescence_risk,
                    total_cost_percentage=total_cost_percentage,
                    qty_on_hand=item_data.get('qty_on_hand', 0)
                ))
                
            except Exception as e:
                logger.error(f"Error calculating carrying costs for {item_name}: {e}")
                continue
        
        return results
    
    def analyze_supplier_performance(self, sales_data: pd.DataFrame, 
                                   inventory_data: Dict) -> List[SupplierPerformanceMetrics]:
        """
        Analyze supplier performance metrics
        """
        logger.info("Analyzing supplier performance...")
        
        # Group items by supplier/vendor
        supplier_items = {}
        for item_name, item_data in inventory_data.items():
            vendor = item_data.get('vendor', 'Unknown')
            if vendor not in supplier_items:
                supplier_items[vendor] = []
            supplier_items[vendor].append(item_name)
        
        results = []
        
        for supplier_name, items in supplier_items.items():
            try:
                # Calculate supplier metrics
                total_items = len(items)
                total_spend = sum(inventory_data[item].get('purchase_cost', 0) * 
                                inventory_data[item].get('qty_on_hand', 0) for item in items)
                
                # Calculate average lead time (simplified - using a default)
                avg_lead_time = 14  # Default 14 days
                
                # Calculate on-time delivery rate (simplified)
                on_time_delivery_rate = 0.95  # Default 95%
                
                # Calculate quality rating (simplified)
                quality_rating = 0.92  # Default 92%
                
                # Calculate cost variance
                costs = [inventory_data[item].get('purchase_cost', 0) for item in items]
                cost_variance = np.std(costs) if len(costs) > 1 else 0
                
                # Calculate performance score
                performance_score = (on_time_delivery_rate * 0.4 + 
                                   quality_rating * 0.3 + 
                                   (1 - cost_variance/max(costs)) * 0.3) if max(costs) > 0 else 0
                
                # Determine risk level
                risk_level = self._determine_supplier_risk(performance_score, on_time_delivery_rate)
                
                results.append(SupplierPerformanceMetrics(
                    supplier_name=supplier_name,
                    total_items=total_items,
                    avg_lead_time=avg_lead_time,
                    on_time_delivery_rate=on_time_delivery_rate,
                    quality_rating=quality_rating,
                    cost_variance=cost_variance,
                    total_spend=total_spend,
                    performance_score=performance_score,
                    risk_level=risk_level
                ))
                
            except Exception as e:
                logger.error(f"Error analyzing supplier {supplier_name}: {e}")
                continue
        
        return results
    
    def analyze_demand_variability(self, sales_data: pd.DataFrame, 
                                 inventory_data: Dict,
                                 forecast_results: Dict) -> List[DemandVariabilityMetrics]:
        """
        Analyze demand variability and forecasting accuracy
        """
        logger.info("Analyzing demand variability...")
        
        results = []
        
        for item_name, item_data in inventory_data.items():
            try:
                # Get sales data for this item
                item_sales = self._get_item_sales(sales_data, item_name)
                
                if len(item_sales) < 10:  # Need minimum data points
                    continue
                
                # Get quantity column
                qty_col = None
                for col in ['quantity', 'qty', 'qty_sold', 'SalesReceiptLineQuantity']:
                    if col in item_sales.columns:
                        qty_col = col
                        break
                
                # Calculate demand statistics
                quantities = item_sales[qty_col].values if qty_col else [1] * len(item_sales)
                demand_mean = np.mean(quantities)
                demand_std = np.std(quantities)
                
                # Calculate coefficient of variation
                coefficient_of_variation = demand_std / demand_mean if demand_mean > 0 else 0
                
                # Calculate seasonality strength (simplified)
                seasonality_strength = self._calculate_seasonality_strength(item_sales)
                
                # Calculate trend strength (simplified)
                trend_strength = self._calculate_trend_strength(item_sales)
                
                # Calculate forecast accuracy if available
                forecast_accuracy = self._calculate_forecast_accuracy(item_name, forecast_results)
                
                # Determine variability rating
                variability_rating = self._rate_variability(coefficient_of_variation)
                
                results.append(DemandVariabilityMetrics(
                    item_name=item_name,
                    coefficient_of_variation=coefficient_of_variation,
                    demand_std_dev=demand_std,
                    demand_mean=demand_mean,
                    seasonality_strength=seasonality_strength,
                    trend_strength=trend_strength,
                    forecast_accuracy=forecast_accuracy,
                    variability_rating=variability_rating
                ))
                
            except Exception as e:
                logger.error(f"Error analyzing demand variability for {item_name}: {e}")
                continue
        
        return results
    
    def generate_analytics_report(self, sales_data: pd.DataFrame, 
                                inventory_data: Dict,
                                abc_classification: Dict,
                                forecast_results: Dict) -> Dict[str, Any]:
        """
        Generate comprehensive analytics report
        """
        logger.info("Generating comprehensive analytics report...")
        
        # Run all analyses
        turnover_metrics = self.analyze_inventory_turnover(sales_data, inventory_data, abc_classification)
        carrying_costs = self.calculate_carrying_costs(inventory_data, turnover_metrics)
        supplier_metrics = self.analyze_supplier_performance(sales_data, inventory_data)
        demand_variability = self.analyze_demand_variability(sales_data, inventory_data, forecast_results)
        
        # Calculate summary statistics
        summary = {
            'total_items_analyzed': len(turnover_metrics),
            'avg_turnover_rate': np.mean([tm.turnover_rate for tm in turnover_metrics]),
            'avg_carrying_cost_percentage': np.mean([cc.total_cost_percentage for cc in carrying_costs]),
            'total_suppliers': len(supplier_metrics),
            'avg_supplier_performance': np.mean([sm.performance_score for sm in supplier_metrics]),
            'high_variability_items': len([dv for dv in demand_variability if dv.variability_rating in ['High', 'Very High']])
        }
        
        return {
            'turnover_metrics': turnover_metrics,
            'carrying_costs': carrying_costs,
            'supplier_metrics': supplier_metrics,
            'demand_variability': demand_variability,
            'summary': summary
        }
    
    def export_analytics_to_excel(self, analytics_report: Dict[str, Any], 
                                output_file: str):
        """
        Export analytics results to Excel
        """
        logger.info(f"Exporting analytics to {output_file}")
        
        with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
            # Convert to DataFrames and export
            if analytics_report['turnover_metrics']:
                turnover_df = pd.DataFrame([vars(tm) for tm in analytics_report['turnover_metrics']])
                turnover_df.to_excel(writer, sheet_name='Inventory_Turnover', index=False)
            
            if analytics_report['carrying_costs']:
                carrying_df = pd.DataFrame([vars(cc) for cc in analytics_report['carrying_costs']])
                carrying_df.to_excel(writer, sheet_name='Carrying_Costs', index=False)
            
            if analytics_report['supplier_metrics']:
                supplier_df = pd.DataFrame([vars(sm) for sm in analytics_report['supplier_metrics']])
                supplier_df.to_excel(writer, sheet_name='Supplier_Performance', index=False)
            
            if analytics_report['demand_variability']:
                demand_df = pd.DataFrame([vars(dv) for dv in analytics_report['demand_variability']])
                demand_df.to_excel(writer, sheet_name='Demand_Variability', index=False)
            
            # Export summary
            summary_df = pd.DataFrame([analytics_report['summary']])
            summary_df.to_excel(writer, sheet_name='Summary', index=False)
    
    # Helper methods
    def _get_item_sales(self, sales_data: pd.DataFrame, item_name: str) -> pd.DataFrame:
        """Get sales data for a specific item"""
        # Check for simplified database column names first
        for col in ['item_name', 'item', 'name']:
            if col in sales_data.columns:
                result = sales_data[sales_data[col] == item_name]
                if len(result) > 0:
                    print(f"DEBUG: Found {len(result)} sales records for {item_name} using column {col}")
                    return result
        
        # Fall back to original Excel column names
        for col in ['ItemRefFullName', 'SalesReceiptLineItemRefFullName', 'InvoiceLineItemRefFullName']:
            if col in sales_data.columns:
                result = sales_data[sales_data[col] == item_name]
                if len(result) > 0:
                    print(f"DEBUG: Found {len(result)} sales records for {item_name} using column {col}")
                    return result
        
        print(f"DEBUG: No sales data found for {item_name}")
        return pd.DataFrame()
    
    def _rate_turnover_performance(self, turnover_rate: float, abc_class: str) -> str:
        """Rate turnover performance based on ABC class"""
        if abc_class == 'A':
            if turnover_rate >= 12: return 'Excellent'
            elif turnover_rate >= 8: return 'Good'
            elif turnover_rate >= 4: return 'Fair'
            else: return 'Poor'
        elif abc_class == 'B':
            if turnover_rate >= 8: return 'Excellent'
            elif turnover_rate >= 6: return 'Good'
            elif turnover_rate >= 3: return 'Fair'
            else: return 'Poor'
        else:  # C class
            if turnover_rate >= 6: return 'Excellent'
            elif turnover_rate >= 4: return 'Good'
            elif turnover_rate >= 2: return 'Fair'
            else: return 'Poor'
    
    def _determine_supplier_risk(self, performance_score: float, on_time_rate: float) -> str:
        """Determine supplier risk level"""
        if performance_score >= 0.9 and on_time_rate >= 0.95:
            return 'Low'
        elif performance_score >= 0.7 and on_time_rate >= 0.85:
            return 'Medium'
        else:
            return 'High'
    
    def _calculate_seasonality_strength(self, item_sales: pd.DataFrame) -> float:
        """Calculate seasonality strength (simplified)"""
        if len(item_sales) < 12:
            return 0.0
        
        # Get date column
        date_col = None
        for col in ['date', 'txn_date', 'transaction_date', 'TxnDate']:
            if col in item_sales.columns:
                date_col = col
                break
        
        if date_col is None:
            return 0.0
        
        # Group by month and calculate variance
        item_sales['month'] = pd.to_datetime(item_sales[date_col]).dt.month
        
        # Get quantity column
        qty_col = None
        for col in ['quantity', 'qty', 'qty_sold', 'SalesReceiptLineQuantity']:
            if col in item_sales.columns:
                qty_col = col
                break
        
        if qty_col is None:
            return 0.0
        
        monthly_sales = item_sales.groupby('month')[qty_col].sum()
        
        if len(monthly_sales) < 3:
            return 0.0
        
        # Calculate coefficient of variation for monthly sales
        cv = monthly_sales.std() / monthly_sales.mean() if monthly_sales.mean() > 0 else 0
        return min(cv, 1.0)
    
    def _calculate_trend_strength(self, item_sales: pd.DataFrame) -> float:
        """Calculate trend strength (simplified)"""
        if len(item_sales) < 10:
            return 0.0
        
        # Get quantity column
        qty_col = None
        for col in ['quantity', 'qty', 'qty_sold', 'SalesReceiptLineQuantity']:
            if col in item_sales.columns:
                qty_col = col
                break
        
        if qty_col is None:
            return 0.0
        
        # Calculate linear trend
        x = np.arange(len(item_sales))
        y = item_sales[qty_col].values
        
        slope, _, r_value, _, _ = stats.linregress(x, y)
        
        # Return R-squared as trend strength
        return r_value ** 2
    
    def _calculate_forecast_accuracy(self, item_name: str, forecast_results: Dict) -> float:
        """Calculate forecast accuracy (simplified)"""
        if item_name not in forecast_results:
            return 0.0
        
        # This would need actual forecast vs actual comparison
        # For now, return a default value
        return 0.85
    
    def _rate_variability(self, coefficient_of_variation: float) -> str:
        """Rate demand variability"""
        if coefficient_of_variation < 0.5:
            return 'Low'
        elif coefficient_of_variation < 1.0:
            return 'Medium'
        elif coefficient_of_variation < 1.5:
            return 'High'
        else:
            return 'Very High' 