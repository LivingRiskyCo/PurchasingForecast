#!/usr/bin/env python3
"""
Pricing Analyzer for intelligent price recommendations
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

@dataclass
class PricingTier:
    """Pricing tier configuration"""
    name: str
    markup_percentage: float
    min_margin: float
    target_margin: float
    max_margin: float

@dataclass
class PriceRecommendation:
    """Price recommendation for an item"""
    item_name: str
    current_price: float
    recommended_price: float
    cost: float
    margin_percentage: float
    tier: str
    reasoning: str
    confidence: float

class PricingAnalyzer:
    """
    Advanced pricing analyzer with multiple strategies
    """
    
    def __init__(self):
        # Define pricing tiers
        self.pricing_tiers = {
            'A': PricingTier('Premium', 0.40, 0.25, 0.35, 0.50),
            'B': PricingTier('Standard', 0.30, 0.20, 0.28, 0.40),
            'C': PricingTier('Economy', 0.20, 0.15, 0.22, 0.30)
        }
        
        # Historical pricing data
        self.historical_prices = {}
        self.competitor_prices = {}
        
    def analyze_cost_trends(self, sales_data: pd.DataFrame, inventory_data: Dict) -> Dict:
        """
        Analyze cost trends over time
        """
        logger.info("Analyzing cost trends...")
        
        # Group by item and calculate cost trends
        cost_analysis = {}
        
        for item_name, item_data in inventory_data.items():
            # Check if purchase_cost exists and is valid
            if 'purchase_cost' not in item_data or item_data['purchase_cost'] <= 0:
                continue
                
            # Get sales data for this item - try different column names
            item_column = None
            for col in ['ItemRefFullName', 'SalesReceiptLineItemRefFullName', 'InvoiceLineItemRefFullName']:
                if col in sales_data.columns:
                    item_column = col
                    break
            
            if item_column is None:
                logger.warning(f"No item column found in sales data")
                continue
                
            item_sales = sales_data[sales_data[item_column] == item_name]
            
            if len(item_sales) == 0:
                continue
            
            # Calculate cost trends
            cost_analysis[item_name] = {
                'current_cost': item_data['purchase_cost'],
                'average_cost': item_data['average_cost'],
                'cost_variance': abs(item_data['purchase_cost'] - item_data['average_cost']),
                'sales_volume': len(item_sales),
                'total_revenue': item_sales['SalesReceiptLineAmount'].sum() if 'SalesReceiptLineAmount' in item_sales.columns else 0,
                'avg_price': item_sales['SalesReceiptLineAmount'].mean() if 'SalesReceiptLineAmount' in item_sales.columns else 0
            }
        
        return cost_analysis
    
    def calculate_optimal_pricing(self, item_name: str, item_data: Dict, 
                                cost_analysis: Dict, abc_class: str) -> PriceRecommendation:
        """
        Calculate optimal pricing based on multiple factors
        """
        if item_name not in cost_analysis:
            return None
            
        analysis = cost_analysis[item_name]
        tier = self.pricing_tiers.get(abc_class, self.pricing_tiers['C'])
        
        current_price = analysis['avg_price']
        current_cost = analysis['current_cost']
        
        if current_cost <= 0:
            return None
        
        # Calculate recommended price using multiple strategies
        strategies = []
        
        # Strategy 1: Cost-plus pricing
        cost_plus_price = current_cost * (1 + tier.markup_percentage)
        strategies.append(('Cost-plus', cost_plus_price, 0.3))
        
        # Strategy 2: Margin-based pricing
        target_margin_price = current_cost / (1 - tier.target_margin)
        strategies.append(('Margin-based', target_margin_price, 0.4))
        
        # Strategy 3: Historical pricing adjustment
        if current_price > 0:
            # Adjust based on cost changes
            cost_change_ratio = current_cost / analysis['average_cost'] if analysis['average_cost'] > 0 else 1
            historical_adjusted = current_price * cost_change_ratio
            strategies.append(('Historical-adjusted', historical_adjusted, 0.3))
        
        # Weighted average of strategies
        total_weight = sum(weight for _, _, weight in strategies)
        recommended_price = sum(price * weight for _, price, weight in strategies) / total_weight
        
        # Apply constraints
        min_price = current_cost * (1 + tier.min_margin)
        max_price = current_cost * (1 + tier.max_margin)
        recommended_price = max(min_price, min(recommended_price, max_price))
        
        # Calculate margin
        margin_percentage = (recommended_price - current_cost) / recommended_price
        
        # Determine reasoning
        reasoning = []
        if recommended_price > current_price:
            reasoning.append("Price increase recommended due to cost increases")
        elif recommended_price < current_price:
            reasoning.append("Price decrease recommended to improve competitiveness")
        else:
            reasoning.append("Current pricing appears optimal")
        
        if margin_percentage < tier.target_margin:
            reasoning.append(f"Margin below target ({margin_percentage:.1%} vs {tier.target_margin:.1%})")
        
        # Calculate confidence based on data quality
        confidence = min(0.9, 0.5 + (analysis['sales_volume'] / 100) * 0.4)
        
        return PriceRecommendation(
            item_name=item_name,
            current_price=current_price,
            recommended_price=recommended_price,
            cost=current_cost,
            margin_percentage=margin_percentage,
            tier=abc_class,
            reasoning="; ".join(reasoning),
            confidence=confidence
        )
    
    def analyze_competitor_pricing(self, competitor_data: Dict) -> Dict:
        """
        Analyze competitor pricing data
        """
        logger.info("Analyzing competitor pricing...")
        
        competitor_analysis = {}
        
        for item_name, prices in competitor_data.items():
            if not prices:
                continue
                
            competitor_analysis[item_name] = {
                'min_price': min(prices),
                'max_price': max(prices),
                'avg_price': np.mean(prices),
                'median_price': np.median(prices),
                'price_range': max(prices) - min(prices),
                'competitor_count': len(prices)
            }
        
        return competitor_analysis
    
    def generate_pricing_report(self, sales_data: pd.DataFrame, inventory_data: Dict,
                              abc_classification: Dict, competitor_data: Optional[Dict] = None) -> List[PriceRecommendation]:
        """
        Generate comprehensive pricing recommendations
        """
        logger.info("Generating pricing recommendations...")
        
        # Analyze cost trends
        cost_analysis = self.analyze_cost_trends(sales_data, inventory_data)
        
        # Analyze competitor pricing if available
        competitor_analysis = {}
        if competitor_data:
            competitor_analysis = self.analyze_competitor_pricing(competitor_data)
        
        # Generate recommendations
        recommendations = []
        
        for item_name, item_data in inventory_data.items():
            # Check if is_active exists and is True
            if 'is_active' in item_data and not item_data['is_active']:
                continue
                
            abc_class = abc_classification.get(item_name, 'C')
            
            # Calculate optimal pricing
            recommendation = self.calculate_optimal_pricing(
                item_name, item_data, cost_analysis, abc_class
            )
            
            if recommendation:
                # Adjust based on competitor analysis if available
                if item_name in competitor_analysis:
                    comp_analysis = competitor_analysis[item_name]
                    
                    # If our price is significantly higher than competitors
                    if recommendation.recommended_price > comp_analysis['max_price'] * 1.1:
                        recommendation.recommended_price = comp_analysis['max_price'] * 1.05
                        recommendation.reasoning += "; Adjusted for competitor pricing"
                    
                    # If our price is significantly lower than competitors
                    elif recommendation.recommended_price < comp_analysis['min_price'] * 0.9:
                        recommendation.recommended_price = comp_analysis['min_price'] * 0.95
                        recommendation.reasoning += "; Increased to match market rates"
                
                recommendations.append(recommendation)
        
        # Sort by potential impact (price change percentage)
        recommendations.sort(key=lambda x: abs(x.recommended_price - x.current_price) / x.current_price 
                          if x.current_price > 0 else 0, reverse=True)
        
        logger.info(f"Generated {len(recommendations)} pricing recommendations")
        return recommendations
    
    def export_pricing_report(self, recommendations: List[PriceRecommendation], 
                            output_file: str):
        """
        Export pricing recommendations to Excel
        """
        logger.info("Exporting pricing report...")
        
        # Convert to DataFrame
        data = []
        for rec in recommendations:
            price_change = rec.recommended_price - rec.current_price
            price_change_pct = (price_change / rec.current_price * 100) if rec.current_price > 0 else 0
            
            data.append({
                'Item Name': rec.item_name,
                'ABC Class': rec.tier,
                'Current Price': round(rec.current_price, 2),
                'Recommended Price': round(rec.recommended_price, 2),
                'Price Change': round(price_change, 2),
                'Price Change %': round(price_change_pct, 1),
                'Cost': round(rec.cost, 2),
                'Margin %': round(rec.margin_percentage * 100, 1),
                'Confidence': round(rec.confidence * 100, 1),
                'Reasoning': rec.reasoning
            })
        
        df = pd.DataFrame(data)
        
        # Export to Excel
        with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Pricing Recommendations', index=False)
            
            # Add summary sheet
            summary_data = {
                'Metric': [
                    'Total Items',
                    'Items with Price Increases',
                    'Items with Price Decreases',
                    'Average Price Change %',
                    'Total Revenue Impact',
                    'High Confidence Recommendations'
                ],
                'Value': [
                    len(recommendations),
                    len([r for r in recommendations if r.recommended_price > r.current_price]),
                    len([r for r in recommendations if r.recommended_price < r.current_price]),
                    round(np.mean([(r.recommended_price - r.current_price) / r.current_price * 100 
                                 for r in recommendations if r.current_price > 0]), 1),
                    round(sum([r.recommended_price - r.current_price for r in recommendations]), 2),
                    len([r for r in recommendations if r.confidence > 0.7])
                ]
            }
            summary_df = pd.DataFrame(summary_data)
            summary_df.to_excel(writer, sheet_name='Summary', index=False)
        
        logger.info(f"Pricing report exported to {output_file}")

if __name__ == "__main__":
    # Test the pricing analyzer
    analyzer = PricingAnalyzer()
    print("Pricing analyzer initialized successfully") 