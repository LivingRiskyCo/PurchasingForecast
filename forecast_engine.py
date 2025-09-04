#!/usr/bin/env python3
"""
Advanced Forecasting Engine for Sales and Inventory Management
Optimized for Performance
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, List, Optional, Tuple
import logging
from pathlib import Path
import pickle
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error
import warnings
from enum import Enum
from dataclasses import dataclass
import time
from functools import lru_cache
warnings.filterwarnings('ignore')

logger = logging.getLogger(__name__)

class ForecastMethod(Enum):
    """Forecasting methods available"""
    LINEAR = "linear"
    SEASONAL = "seasonal"
    MOVING_AVERAGE = "moving_average"
    EXPONENTIAL = "exponential"
    EXPONENTIAL_SMOOTHING = "exponential_smoothing"
    RANDOM_FOREST = "random_forest"
    WEIGHTED_AVERAGE = "weighted_average"
    ALL = "all"

@dataclass
class ForecastResult:
    """Result of a forecasting operation"""
    item_name: str
    forecast_periods: int
    quantities: List[float]
    amounts: List[float]
    confidence: float
    method: str
    abc_class: str
    total_value: float
    trend_direction: str

class AdvancedForecastEngine:
    """
    Advanced forecasting engine with enhanced features and result tracking
    Optimized for performance with caching and efficient data processing
    """
    
    def __init__(self, forecast_period: int = 30, alpha: float = 0.3):
        self.forecast_period = forecast_period
        self.alpha = alpha
        self.results = []
        self._cache = {}  # Performance cache
        self._abc_cache = None  # ABC classification cache
        self._column_mapping_cache = {}  # Column mapping cache
        
    def _get_column_mapping(self, data: pd.DataFrame, column_types: List[str]) -> Dict[str, str]:
        """Cache column mappings to avoid repeated searches"""
        cache_key = f"{id(data)}_{'_'.join(column_types)}"
        if cache_key in self._column_mapping_cache:
            return self._column_mapping_cache[cache_key]
        
        mapping = {}
        for col_type in column_types:
            if col_type == 'item':
                # Check for simplified database column names first
                for col in ['item_name', 'item', 'name']:
                    if col in data.columns:
                        mapping[col_type] = col
                        break
                else:
                    # Fall back to original Excel column names
                    for col in ['ItemRefFullName', 'SalesReceiptLineItemRefFullName', 'InvoiceLineItemRefFullName']:
                        if col in data.columns:
                            mapping[col_type] = col
                            break
            elif col_type == 'quantity':
                # Check for simplified database column names first
                for col in ['quantity', 'qty', 'qty_sold']:
                    if col in data.columns:
                        mapping[col_type] = col
                        break
                else:
                    # Fall back to original Excel column names
                    for col in ['SalesReceiptLineQuantity', 'InvoiceLineQuantity', 'Quantity', 'Qty']:
                        if col in data.columns:
                            mapping[col_type] = col
                            break
            elif col_type == 'amount':
                # Check for simplified database column names first
                for col in ['amount', 'total', 'revenue']:
                    if col in data.columns:
                        mapping[col_type] = col
                        break
                else:
                    # Fall back to original Excel column names
                    for col in ['SalesReceiptLineAmount', 'InvoiceLineAmount', 'Amount', 'Total']:
                        if col in data.columns:
                            mapping[col_type] = col
                            break
            elif col_type == 'date':
                # Check for simplified database column names first
                for col in ['date', 'txn_date', 'transaction_date']:
                    if col in data.columns:
                        mapping[col_type] = col
                        break
                else:
                    # Fall back to original Excel column names
                    for col in ['TxnDate', 'Date', 'TransactionDate']:
                        if col in data.columns:
                            mapping[col_type] = col
                            break
        
        self._column_mapping_cache[cache_key] = mapping
        return mapping
    
    def _preprocess_sales_data(self, sales_data: pd.DataFrame) -> pd.DataFrame:
        """Preprocess sales data once to avoid repeated processing"""
        if 'preprocessed' in sales_data.attrs:
            return sales_data
        
        # Create a copy to avoid modifying original
        processed_data = sales_data.copy()
        
        # Find and standardize column names
        mapping = self._get_column_mapping(processed_data, ['item', 'quantity', 'amount', 'date'])
        
        # Debug logging
        logger.info(f"Column mapping: {mapping}")
        logger.info(f"Available columns: {list(processed_data.columns)}")
        
        # Standardize column names
        if 'item' in mapping:
            processed_data['item_name'] = processed_data[mapping['item']].astype(str)
        if 'quantity' in mapping:
            processed_data['quantity'] = pd.to_numeric(processed_data[mapping['quantity']], errors='coerce')
        if 'amount' in mapping:
            processed_data['amount'] = pd.to_numeric(processed_data[mapping['amount']], errors='coerce')
        if 'date' in mapping:
            logger.info(f"Converting date column '{mapping['date']}' to datetime")
            logger.info(f"Date column sample values: {processed_data[mapping['date']].head()}")
            processed_data['date'] = pd.to_datetime(processed_data[mapping['date']], errors='coerce')
            logger.info(f"Date column after conversion: {processed_data['date'].dtype}")
        else:
            logger.warning("No date column found in mapping")
        
        # Remove rows with missing critical data
        processed_data = processed_data.dropna(subset=['item_name', 'quantity', 'amount'])
        
        # Mark as preprocessed
        processed_data.attrs['preprocessed'] = True
        
        return processed_data
    
    def calculate_abc_classification(self, sales_data: pd.DataFrame, inventory_data: pd.DataFrame) -> Dict[str, str]:
        """
        Calculate ABC classification for all items based on revenue
        Optimized with caching
        """
        # Use cached result if available
        if self._abc_cache is not None:
            return self._abc_cache
        
        try:
            # Preprocess sales data
            processed_sales = self._preprocess_sales_data(sales_data)
            
            if 'item_name' not in processed_sales.columns or 'amount' not in processed_sales.columns:
                logger.warning("Required columns not found for ABC classification")
                return {}
            
            # Calculate total revenue by item (optimized)
            item_revenue = processed_sales.groupby('item_name')['amount'].sum()
            
            if item_revenue.empty:
                return {}
            
            # Sort by revenue descending
            item_revenue = item_revenue.sort_values(ascending=False)
            
            # Calculate cumulative percentage (vectorized)
            total_revenue = item_revenue.sum()
            if total_revenue == 0:
                return {}
            
            cumulative_percentage = (item_revenue.cumsum() / total_revenue) * 100
            
            # Classify items (vectorized)
            abc_classification = {}
            abc_classification.update({item: "A" for item in cumulative_percentage[cumulative_percentage <= 80].index})
            abc_classification.update({item: "B" for item in cumulative_percentage[(cumulative_percentage > 80) & (cumulative_percentage <= 95)].index})
            abc_classification.update({item: "C" for item in cumulative_percentage[cumulative_percentage > 95].index})
            
            # Cache the result
            self._abc_cache = abc_classification
            return abc_classification
            
        except Exception as e:
            logger.error(f"Error calculating ABC classification: {e}")
            return {}
    
    def _prepare_time_series_data_optimized(self, data: pd.DataFrame) -> pd.DataFrame:
        """Optimized time series data preparation with caching"""
        # Create cache key based on data hash
        cache_key = hash(str(data.shape) + str(sorted(data.columns)))
        if cache_key in self._cache:
            return self._cache[cache_key]
        
        try:
            # Use preprocessed data if available
            if 'preprocessed' in data.attrs:
                processed_data = data
            else:
                processed_data = self._preprocess_sales_data(data)
            
            if len(processed_data) == 0:
                return pd.DataFrame()
            
            # Ensure we have required columns
            required_cols = ['item_name', 'quantity', 'amount', 'date']
            if not all(col in processed_data.columns for col in required_cols):
                logger.warning("Missing required columns for time series preparation")
                return pd.DataFrame()
            
            # Debug logging for date column
            logger.info(f"Date column type: {processed_data['date'].dtype}")
            logger.info(f"Date column sample: {processed_data['date'].head()}")
            
            # Create monthly aggregation efficiently
            processed_data['month'] = processed_data['date'].dt.to_period('M')
            
            # Aggregate by month (vectorized operations)
            ts_data = processed_data.groupby('month').agg({
                'quantity': 'sum',
                'amount': 'sum'
            }).reset_index()
            
            # Ensure positive values
            ts_data['quantity'] = ts_data['quantity'].clip(lower=0)
            ts_data['amount'] = ts_data['amount'].clip(lower=0)
            
            # Sort by month
            ts_data = ts_data.sort_values('month')
            
            # Cache the result
            self._cache[cache_key] = ts_data
            return ts_data
            
        except Exception as e:
            logger.error(f"Error preparing time series data: {e}")
            return pd.DataFrame()
    
    def generate_forecast(self, sales_data: pd.DataFrame, items: pd.DataFrame = None, 
                         method: ForecastMethod = ForecastMethod.WEIGHTED_AVERAGE,
                         progress_callback=None, active_items_only: bool = True) -> List[ForecastResult]:
        """
        Generate forecast for multiple items using the specified method
        Optimized for performance with progress tracking
        """
        start_time = time.time()
        results = []
        
        # Preprocess sales data once
        processed_sales = self._preprocess_sales_data(sales_data)
        
        if len(processed_sales) == 0:
            logger.warning("No valid sales data found")
            return []
        
        # Get unique items efficiently
        if items is None or (hasattr(items, 'empty') and items.empty):
            try:
                # Ensure item_name column is string type
                processed_sales['item_name'] = processed_sales['item_name'].astype(str)
                if hasattr(processed_sales['item_name'], 'unique'):
                    unique_items = processed_sales['item_name'].unique()
                else:
                    # Fallback if unique method is not available
                    unique_items = processed_sales['item_name'].drop_duplicates().values
            except Exception as e:
                logger.error(f"Error getting unique items from sales data: {e}")
                return []
        else:
            # Use items from inventory data
            item_column = None
            for col in ['full_name', 'sku', 'item_name', 'ItemRefFullName', 'ItemName', 'Name']:
                if col in items.columns:
                    item_column = col
                    break
            
            if item_column is None:
                logger.warning("No item column found in inventory data")
                return []
            
            # Safely get unique items with defensive programming
            try:
                # Convert to string to ensure consistent data types
                items[item_column] = items[item_column].astype(str)
                if hasattr(items[item_column], 'unique'):
                    unique_items = items[item_column].unique()
                else:
                    # Fallback if unique method is not available
                    unique_items = items[item_column].drop_duplicates().values
            except Exception as e:
                logger.error(f"Error getting unique items from inventory data: {e}")
                return []
        
        logger.info(f"Processing {len(unique_items)} items for forecasting")
        
        # Calculate ABC classification once
        abc_classification = self.calculate_abc_classification(processed_sales, items)
        
        # Filter for active items only if requested
        if active_items_only and items is not None:
            # Get active items from inventory data
            active_items = []
            for _, row in items.iterrows():
                item_name = row.get('full_name', row.get('sku', row.get('item_name', '')))
                is_active = row.get('is_active', True)  # Default to True if not specified
                if is_active:
                    active_items.append(str(item_name))
            
            if active_items:
                # Filter unique_items to only include active items
                unique_items = [item for item in unique_items if str(item) in active_items]
                logger.info(f"Filtered to {len(unique_items)} active items")
        
        # Process items in batches for better performance
        batch_size = 50
        total_items = len(unique_items)
        
        for i in range(0, total_items, batch_size):
            batch_items = unique_items[i:i + batch_size]
            
            for j, item_name in enumerate(batch_items):
                try:
                    # Update progress
                    if progress_callback:
                        progress = (i + j) / total_items * 100
                        progress_callback(progress)
                    
                    # Filter sales data for this item efficiently with defensive programming
                    try:
                        # Ensure item_name is a string for comparison
                        item_name_str = str(item_name) if item_name is not None else ""
                        # Convert item_name column to string for safe comparison
                        processed_sales['item_name_str'] = processed_sales['item_name'].astype(str)
                        item_sales = processed_sales[processed_sales['item_name_str'] == item_name_str]
                        # Clean up temporary column
                        processed_sales.drop('item_name_str', axis=1, inplace=True)
                    except Exception as e:
                        logger.error(f"Error filtering sales data for item {item_name}: {e}")
                        continue
                    
                    if len(item_sales) < 3:  # Need at least 3 data points
                        continue
                    
                    # Prepare time series data (cached)
                    ts_data = self._prepare_time_series_data_optimized(item_sales)
                    
                    if len(ts_data) < 3:
                        continue
                    
                    # Generate forecast using the specified method
                    forecast_data = self._generate_method_forecast(ts_data, method)
                    
                    if forecast_data:
                        # Get ABC class for this item
                        abc_class = abc_classification.get(item_name, "C")
                        
                        # Calculate metrics efficiently
                        avg_daily_sales = ts_data['amount'].mean()
                        forecast_qty = sum(forecast_data['quantities'])
                        total_value = sum(forecast_data['amounts'])
                        suggested_qty = max(forecast_qty, avg_daily_sales * 30)
                        days_on_hand = suggested_qty / avg_daily_sales if avg_daily_sales > 0 else 0
                        
                        # Create result object
                        result = ForecastResult(
                            item_name=item_name,
                            forecast_periods=self.forecast_period,
                            quantities=forecast_data['quantities'],
                            amounts=forecast_data['amounts'],
                            confidence=forecast_data.get('confidence', 0.5),
                            method=method.value,
                            abc_class=abc_class,
                            total_value=total_value,
                            trend_direction=forecast_data.get('trend_direction', 'stable')
                        )
                        
                        # Add additional attributes for GUI compatibility
                        result.avg_daily_sales = avg_daily_sales
                        result.forecast_qty = forecast_qty
                        result.suggested_qty = suggested_qty
                        result.days_on_hand = days_on_hand
                        
                        results.append(result)
                        
                except Exception as e:
                    logger.error(f"Error generating forecast for item {item_name}: {e}")
                    continue
        
        # Clear cache periodically to prevent memory issues
        if len(self._cache) > 1000:
            self._cache.clear()
        
        elapsed_time = time.time() - start_time
        logger.info(f"Forecast generation completed in {elapsed_time:.2f} seconds for {len(results)} items")
        
        return results
    

    
    def _generate_method_forecast(self, ts_data: pd.DataFrame, method: ForecastMethod) -> Optional[Dict]:
        """Generate forecast using the specified method"""
        try:
            if method == ForecastMethod.LINEAR:
                return self._linear_forecast(ts_data, self.forecast_period)
            elif method == ForecastMethod.SEASONAL:
                return self._seasonal_forecast(ts_data, self.forecast_period)
            elif method == ForecastMethod.MOVING_AVERAGE:
                return self._moving_average_forecast(ts_data, self.forecast_period)
            elif method == ForecastMethod.EXPONENTIAL:
                return self._exponential_smoothing_forecast(ts_data, self.forecast_period)
            elif method == ForecastMethod.EXPONENTIAL_SMOOTHING:
                return self._exponential_smoothing_forecast(ts_data, self.forecast_period)
            elif method == ForecastMethod.WEIGHTED_AVERAGE:
                return self._weighted_average_forecast(ts_data, self.forecast_period)
            elif method == ForecastMethod.RANDOM_FOREST:
                return self._random_forest_forecast(ts_data, self.forecast_period)
            else:
                logger.warning(f"Unknown forecast method: {method}")
                return None
        except Exception as e:
            logger.error(f"Error in _generate_method_forecast: {e}")
            return None
    
    def _classify_abc(self, ts_data: pd.DataFrame) -> str:
        """Classify item based on ABC analysis"""
        if ts_data.empty:
            return "C"
        
        total_value = ts_data['amount'].sum()
        if total_value == 0:
            return "C"
        
        # Calculate cumulative percentage
        sorted_data = ts_data.sort_values('amount', ascending=False)
        cumulative_percentage = (sorted_data['amount'].cumsum() / total_value) * 100
        
        # ABC classification based on cumulative percentage
        if cumulative_percentage.iloc[0] >= 80:
            return "A"
        elif cumulative_percentage.iloc[0] >= 95:
            return "B"
        else:
            return "C"
    
    def _linear_forecast(self, ts_data: pd.DataFrame, periods: int) -> Dict:
        """Generate linear regression forecast"""
        if len(ts_data) < 2:
            return None
            
        X = np.arange(len(ts_data)).reshape(-1, 1)
        y_qty = ts_data['quantity'].values
        y_amt = ts_data['amount'].values
        
        # Fit models
        model_qty = LinearRegression()
        model_amt = LinearRegression()
        
        model_qty.fit(X, y_qty)
        model_amt.fit(X, y_amt)
        
        # Generate forecasts
        future_X = np.arange(len(ts_data), len(ts_data) + periods).reshape(-1, 1)
        forecast_qty = model_qty.predict(future_X)
        forecast_amt = model_amt.predict(future_X)
        
        # CRITICAL FIX: Convert monthly average to daily rate
        # The time series data is aggregated by month, so we need to convert to daily
        # Check if this is monthly data (typical monthly sales > 1)
        if np.mean(forecast_qty) > 1 and len(forecast_qty) > 0:
            # This appears to be monthly data, convert to daily rate
            # Use average days per month (30.44)
            days_per_month = 30.44
            forecast_qty = forecast_qty / days_per_month
            forecast_amt = forecast_amt / days_per_month
            print(f"DEBUG: Converted monthly average {np.mean(forecast_qty) * days_per_month:.2f} to daily rate {np.mean(forecast_qty):.3f}")
        
        return {
            "quantities": forecast_qty.tolist(),
            "amounts": forecast_amt.tolist(),
            "confidence": min(model_qty.score(X, y_qty), model_amt.score(X, y_amt)),
            "trend_direction": "increasing" if model_qty.coef_[0] > 0 else "decreasing"
        }
    
    def _seasonal_forecast(self, ts_data: pd.DataFrame, periods: int) -> Dict:
        """Generate seasonal forecast using decomposition"""
        if len(ts_data) < 12:
            return None
        
        # Calculate seasonal averages
        seasonal_pattern = ts_data.groupby(ts_data['month'].str[-2:]).agg({
            'quantity': 'mean',
            'amount': 'mean'
        })
        
        # Generate forecast using seasonal pattern
        forecast_qty = []
        forecast_amt = []
        
        for i in range(periods):
            month_idx = i % 12
            forecast_qty.append(seasonal_pattern.iloc[month_idx]['quantity'])
            forecast_amt.append(seasonal_pattern.iloc[month_idx]['amount'])
        
        # CRITICAL FIX: Convert monthly average to daily rate
        # The time series data is aggregated by month, so we need to convert to daily
        # Check if this is monthly data (typical monthly sales > 1)
        if np.mean(forecast_qty) > 1 and len(forecast_qty) > 0:
            # This appears to be monthly data, convert to daily rate
            # Use average days per month (30.44)
            days_per_month = 30.44
            forecast_qty = [q / days_per_month for q in forecast_qty]
            forecast_amt = [a / days_per_month for a in forecast_amt]
            print(f"DEBUG: Converted monthly average {np.mean(forecast_qty) * days_per_month:.2f} to daily rate {np.mean(forecast_qty):.3f}")
        
        return {
            "quantities": forecast_qty,
            "amounts": forecast_amt,
            "confidence": 0.7,
            "trend_direction": "seasonal"
        }
    
    def _moving_average_forecast(self, ts_data: pd.DataFrame, periods: int) -> Dict:
        """Generate moving average forecast"""
        window = min(6, len(ts_data) // 2)
        
        if window < 2:
            return None
        
        # Calculate moving averages
        ma_qty = ts_data['quantity'].rolling(window=window).mean()
        ma_amt = ts_data['amount'].rolling(window=window).mean()
        
        # Use the last moving average value for forecast
        last_ma_qty = ma_qty.iloc[-1]
        last_ma_amt = ma_amt.iloc[-1]
        
        # CRITICAL FIX: Convert monthly average to daily rate
        # The time series data is aggregated by month, so we need to convert to daily
        # Check if this is monthly data (typical monthly sales > 1)
        if last_ma_qty > 1 and len(ts_data) > 0:
            # This appears to be monthly data, convert to daily rate
            # Use average days per month (30.44)
            days_per_month = 30.44
            last_ma_qty = last_ma_qty / days_per_month
            last_ma_amt = last_ma_amt / days_per_month
            print(f"DEBUG: Converted monthly average {last_ma_qty * days_per_month:.2f} to daily rate {last_ma_qty:.3f}")
        
        forecast_qty = [last_ma_qty] * periods
        forecast_amt = [last_ma_amt] * periods
        
        return {
            "quantities": forecast_qty,
            "amounts": forecast_amt,
            "confidence": 0.6,
            "trend_direction": "stable"
        }
    
    def _exponential_smoothing_forecast(self, ts_data: pd.DataFrame, periods: int) -> Dict:
        """Generate exponential smoothing forecast"""
        if len(ts_data) < 3:
            return None
        
        try:
            # Get the time series values
            values_qty = ts_data['quantity'].values
            values_amt = ts_data['amount'].values
            
            # Apply exponential smoothing
            alpha = self.alpha
            smoothed_qty = [values_qty[0]]
            smoothed_amt = [values_amt[0]]
            
            for i in range(1, len(values_qty)):
                smoothed_qty.append(alpha * values_qty[i] + (1 - alpha) * smoothed_qty[i-1])
                smoothed_amt.append(alpha * values_amt[i] + (1 - alpha) * smoothed_amt[i-1])
            
            # CRITICAL FIX: Convert monthly average to daily rate
            # The time series data is aggregated by month, so we need to convert to daily
            # Check if this is monthly data (typical monthly sales > 1)
            if smoothed_qty[-1] > 1 and len(values_qty) > 0:
                # This appears to be monthly data, convert to daily rate
                # Use average days per month (30.44)
                days_per_month = 30.44
                smoothed_qty[-1] = smoothed_qty[-1] / days_per_month
                smoothed_amt[-1] = smoothed_amt[-1] / days_per_month
                print(f"DEBUG: Converted monthly average {smoothed_qty[-1] * days_per_month:.2f} to daily rate {smoothed_qty[-1]:.3f}")
            
            # Generate forecast using the last smoothed value
            forecast_qty = [smoothed_qty[-1]] * periods
            forecast_amt = [smoothed_amt[-1]] * periods
            
            # Calculate confidence based on trend consistency
            trend_consistency = 1 - np.std(values_qty) / np.mean(values_qty) if np.mean(values_qty) > 0 else 0.5
            confidence = max(0.1, min(0.9, trend_consistency))
            
            # Determine trend direction
            if len(values_qty) >= 2:
                trend_direction = "increasing" if values_qty[-1] > values_qty[-2] else "decreasing"
            else:
                trend_direction = "stable"
            
            return {
                "quantities": forecast_qty,
                "amounts": forecast_amt,
                "confidence": confidence,
                "trend_direction": trend_direction
            }
            
        except Exception as e:
            logger.error(f"Error in exponential smoothing forecast: {e}")
            return None
    
    def _weighted_average_forecast(self, ts_data: pd.DataFrame, periods: int) -> Dict:
        """Generate forecast using weighted average"""
        try:
            values_qty = ts_data['quantity'].values
            values_amt = ts_data['amount'].values
            
            if len(values_qty) < 3:
                return None
            
            # Ensure values are 1D arrays
            values_qty = np.asarray(values_qty).flatten()
            values_amt = np.asarray(values_amt).flatten()
            
            # Use weighted average with more weight on recent values
            weights = np.linspace(0.1, 1.0, len(values_qty))
            
            # Calculate weighted averages with explicit axis specification
            weighted_avg_qty = np.average(values_qty, weights=weights, axis=0)
            weighted_avg_amt = np.average(values_amt, weights=weights, axis=0)
            
            # CRITICAL FIX: Convert monthly average to daily rate
            # The time series data is aggregated by month, so we need to convert to daily
            # Check if this is monthly data (typical monthly sales > 1)
            if weighted_avg_qty > 1 and len(values_qty) > 0:
                # This appears to be monthly data, convert to daily rate
                # Use average days per month (30.44)
                days_per_month = 30.44
                weighted_avg_qty = weighted_avg_qty / days_per_month
                weighted_avg_amt = weighted_avg_amt / days_per_month
                print(f"DEBUG: Converted monthly average {weighted_avg_qty * days_per_month:.2f} to daily rate {weighted_avg_qty:.3f}")
            
            # Generate forecast using the weighted average
            forecast_qty = [float(max(0, weighted_avg_qty))] * periods
            forecast_amt = [float(max(0, weighted_avg_amt))] * periods
            
            # Add some trend based on recent movement
            if len(values_qty) >= 2:
                recent_trend_qty = float((values_qty[-1] - values_qty[-2]) / max(values_qty[-2], 1))
                recent_trend_amt = float((values_amt[-1] - values_amt[-2]) / max(values_amt[-2], 1))
                
                for i in range(periods):
                    forecast_qty[i] = float(max(0, forecast_qty[i] * (1 + recent_trend_qty * (i + 1) * 0.1)))
                    forecast_amt[i] = float(max(0, forecast_amt[i] * (1 + recent_trend_amt * (i + 1) * 0.1)))
            
            # Calculate confidence based on historical consistency
            mean_qty = np.mean(values_qty) if len(values_qty) > 0 else 0
            mean_amt = np.mean(values_amt) if len(values_amt) > 0 else 0
            
            confidence_qty = max(0.1, min(0.9, 1 - np.std(values_qty) / mean_qty if mean_qty > 0 else 0.5))
            confidence_amt = max(0.1, min(0.9, 1 - np.std(values_amt) / mean_amt if mean_amt > 0 else 0.5))
            confidence = (confidence_qty + confidence_amt) / 2
            
            return {
                'quantities': [float(q) for q in forecast_qty],
                'amounts': [float(a) for a in forecast_amt],
                'confidence': float(confidence),
                'trend_direction': 'increasing' if forecast_qty[-1] > forecast_qty[0] else 'decreasing'
            }
        except Exception as e:
            logger.error(f"Error in weighted average forecast: {e}")
            return None
    
    def _random_forest_forecast(self, ts_data: pd.DataFrame, periods: int) -> Dict:
        """Generate random forest forecast"""
        if len(ts_data) < 5:
            return None
        
        try:
            # Prepare features (time-based features)
            X = np.arange(len(ts_data)).reshape(-1, 1)
            y_qty = ts_data['quantity'].values
            y_amt = ts_data['amount'].values
            
            # Train random forest models
            rf_qty = RandomForestRegressor(n_estimators=50, random_state=42)
            rf_amt = RandomForestRegressor(n_estimators=50, random_state=42)
            
            rf_qty.fit(X, y_qty)
            rf_amt.fit(X, y_amt)
            
            # Generate future time points
            future_X = np.arange(len(ts_data), len(ts_data) + periods).reshape(-1, 1)
            
            # Make predictions
            forecast_qty = rf_qty.predict(future_X)
            forecast_amt = rf_amt.predict(future_X)
            
            # CRITICAL FIX: Convert monthly average to daily rate
            # The time series data is aggregated by month, so we need to convert to daily
            # Check if this is monthly data (typical monthly sales > 1)
            if np.mean(forecast_qty) > 1 and len(forecast_qty) > 0:
                # This appears to be monthly data, convert to daily rate
                # Use average days per month (30.44)
                days_per_month = 30.44
                forecast_qty = forecast_qty / days_per_month
                forecast_amt = forecast_amt / days_per_month
                print(f"DEBUG: Converted monthly average {np.mean(forecast_qty) * days_per_month:.2f} to daily rate {np.mean(forecast_qty):.3f}")
            
            # Calculate confidence based on model performance
            confidence_qty = rf_qty.score(X, y_qty)
            confidence_amt = rf_amt.score(X, y_amt)
            confidence = (confidence_qty + confidence_amt) / 2
            
            return {
                "quantities": forecast_qty.tolist(),
                "amounts": forecast_amt.tolist(),
                "confidence": max(0.1, min(0.9, confidence)),
                "trend_direction": "increasing" if forecast_qty[-1] > forecast_qty[0] else "decreasing"
            }
            
        except Exception as e:
            logger.error(f"Error in random forest forecast: {e}")
            return None
    
    def export_results(self, results: List[ForecastResult], output_file: str):
        """Export forecast results to Excel"""
        data = []
        for result in results:
            data.append({
                'Item Name': result.item_name,
                'Method': result.method,
                'ABC Class': result.abc_class,
                'Forecast Periods': result.forecast_periods,
                'Total Value': result.total_value,
                'Confidence': result.confidence,
                'Trend Direction': result.trend_direction,
                'Average Quantity': np.mean(result.quantities),
                'Average Amount': np.mean(result.amounts)
            })
        
        df = pd.DataFrame(data)
        df.to_excel(output_file, index=False)

class ForecastEngine:
    """
    Advanced forecasting engine with multiple algorithms and trend analysis
    """
    
    def __init__(self, data_manager):
        self.dm = data_manager
        self.cache_dir = Path("cache")
        self.cache_dir.mkdir(exist_ok=True)
        
    def analyze_sales_trends(self, sales_data: pd.DataFrame, item_name: str = None, vendor: str = None) -> Dict:
        """
        Analyze sales trends for overall data or specific item/vendor
        """
        # Find the item column in sales data
        item_column = None
        for col in ['SalesReceiptLineItemRefFullName', 'InvoiceLineItemRefFullName', 'ItemRefFullName']:
            if col in sales_data.columns:
                item_column = col
                break
        
        if item_column is None:
            return {"error": "No item column found in sales data"}
        
        if item_name:
            mask = sales_data[item_column] == item_name
            filtered_data = sales_data[mask].copy()
        elif vendor:
            # Get vendor items and filter
            vendor_items = self._get_vendor_items(vendor)
            mask = sales_data[item_column].isin(vendor_items)
            filtered_data = sales_data[mask].copy()
        else:
            filtered_data = sales_data.copy()
        
        if len(filtered_data) == 0:
            return {"error": "No data found for specified criteria"}
        
        # Convert date columns
        date_col = self._find_date_column(filtered_data)
        if date_col:
            filtered_data[date_col] = pd.to_datetime(filtered_data[date_col], errors='coerce')
            filtered_data = filtered_data.dropna(subset=[date_col])
        
        # Find quantity and amount columns
        quantity_column = None
        amount_column = None
        
        for col in ['SalesReceiptLineQuantity', 'InvoiceLineQuantity', 'Quantity', 'Qty']:
            if col in filtered_data.columns:
                quantity_column = col
                break
        
        for col in ['SalesReceiptLineAmount', 'InvoiceLineAmount', 'Amount', 'Total']:
            if col in filtered_data.columns:
                amount_column = col
                break
        
        if quantity_column is None or amount_column is None:
            return {"error": "Could not find quantity or amount columns"}
        
        # Aggregate by month
        if date_col:
            filtered_data['month'] = filtered_data[date_col].dt.to_period('M')
            monthly_sales = filtered_data.groupby('month').agg({
                quantity_column: 'sum',
                amount_column: 'sum'
            }).reset_index()
            monthly_sales['month'] = monthly_sales['month'].astype(str)
        else:
            # Fallback to year aggregation
            monthly_sales = filtered_data.groupby('year').agg({
                quantity_column: 'sum',
                amount_column: 'sum'
            }).reset_index()
        
        # Calculate trends
        trends = self._calculate_trends(monthly_sales)
        
        return {
            "total_records": len(filtered_data),
            "monthly_data": monthly_sales.to_dict('records'),
            "trends": trends,
            "summary": self._generate_summary_stats(filtered_data)
        }
    
    def generate_forecast(self, sales_data: pd.DataFrame, forecast_periods: int = 12, 
                         item_name: str = None, vendor: str = None, 
                         method: str = 'linear', active_items_only: bool = True) -> Dict:
        """
        Generate sales forecast using multiple algorithms
        """
        # Find the item column in sales data
        item_column = None
        for col in ['SalesReceiptLineItemRefFullName', 'InvoiceLineItemRefFullName', 'ItemRefFullName']:
            if col in sales_data.columns:
                item_column = col
                break
        
        if item_column is None:
            return {"error": "No item column found in sales data"}
        
        if item_name:
            mask = sales_data[item_column] == item_name
            filtered_data = sales_data[mask].copy()
        elif vendor:
            vendor_items = self._get_vendor_items(vendor)
            mask = sales_data[item_column].isin(vendor_items)
            filtered_data = sales_data[mask].copy()
        else:
            filtered_data = sales_data.copy()
        
        if len(filtered_data) == 0:
            return {"error": "No data found for specified criteria"}
        
        # Filter for active items only if requested
        if active_items_only and self.dm.inventory_data is not None:
            active_items = []
            for item_name, item_data in self.dm.inventory_data.items():
                if item_data.get('is_active', True):  # Default to True if not specified
                    active_items.append(item_name)
            
            if active_items:
                # Filter sales data to only include active items
                mask = filtered_data[item_column].isin(active_items)
                filtered_data = filtered_data[mask].copy()
                
                if len(filtered_data) == 0:
                    return {"error": "No active items found in sales data"}
        
        # Prepare time series data
        ts_data = self._prepare_time_series_data(filtered_data)
        
        if len(ts_data) < 3:
            return {"error": "Insufficient data for forecasting"}
        
        # Generate forecasts using different methods
        forecasts = {}
        
        if method == 'linear' or method == 'all':
            forecasts['linear'] = self._linear_forecast(ts_data, forecast_periods)
        
        if method == 'seasonal' or method == 'all':
            forecasts['seasonal'] = self._seasonal_forecast(ts_data, forecast_periods)
        
        if method == 'moving_average' or method == 'all':
            forecasts['moving_average'] = self._moving_average_forecast(ts_data, forecast_periods)
        
        if method == 'exponential' or method == 'all':
            forecasts['exponential'] = self._exponential_smoothing_forecast(ts_data, forecast_periods)
        
        # Calculate confidence intervals
        confidence_intervals = self._calculate_confidence_intervals(forecasts)
        
        return {
            "forecasts": forecasts,
            "confidence_intervals": confidence_intervals,
            "data_points": len(ts_data),
            "forecast_periods": forecast_periods,
            "methods_used": list(forecasts.keys())
        }
    
    def analyze_vendor_performance(self, sales_data: pd.DataFrame, vendor: str) -> Dict:
        """
        Comprehensive vendor performance analysis
        """
        # Find the item column in sales data
        item_column = None
        for col in ['SalesReceiptLineItemRefFullName', 'InvoiceLineItemRefFullName', 'ItemRefFullName']:
            if col in sales_data.columns:
                item_column = col
                break
        
        if item_column is None:
            return {"error": "No item column found in sales data"}
        
        vendor_items = self._get_vendor_items(vendor)
        mask = sales_data[item_column].isin(vendor_items)
        vendor_data = sales_data[mask].copy()
        
        if len(vendor_data) == 0:
            return {"error": f"No sales data found for vendor: {vendor}"}
        
        # Convert dates
        date_col = self._find_date_column(vendor_data)
        if date_col:
            vendor_data[date_col] = pd.to_datetime(vendor_data[date_col], errors='coerce')
            vendor_data = vendor_data.dropna(subset=[date_col])
        
        # Find quantity and amount columns
        quantity_column = None
        amount_column = None
        
        for col in ['SalesReceiptLineQuantity', 'InvoiceLineQuantity', 'Quantity', 'Qty']:
            if col in vendor_data.columns:
                quantity_column = col
                break
        
        for col in ['SalesReceiptLineAmount', 'InvoiceLineAmount', 'Amount', 'Total']:
            if col in vendor_data.columns:
                amount_column = col
                break
        
        if quantity_column is None or amount_column is None:
            return {"error": "Could not find quantity or amount columns"}
        
        # Top performing items
        top_items = vendor_data.groupby(item_column).agg({
            quantity_column: 'sum',
            amount_column: 'sum'
        }).sort_values(amount_column, ascending=False).head(10)
        
        # Monthly trends
        if date_col:
            vendor_data['month'] = vendor_data[date_col].dt.to_period('M')
            monthly_trends = vendor_data.groupby('month').agg({
                quantity_column: 'sum',
                amount_column: 'sum'
            }).reset_index()
        else:
            monthly_trends = vendor_data.groupby('year').agg({
                quantity_column: 'sum',
                amount_column: 'sum'
            }).reset_index()
        
        # Growth analysis
        growth_analysis = self._analyze_growth(monthly_trends)
        
        return {
            "vendor": vendor,
            "total_sales": vendor_data[amount_column].sum(),
            "total_quantity": vendor_data[quantity_column].sum(),
            "unique_items": vendor_data[item_column].nunique(),
            "top_items": top_items.to_dict('index'),
            "monthly_trends": monthly_trends.to_dict('records'),
            "growth_analysis": growth_analysis,
            "data_points": len(vendor_data)
        }
    
    def generate_inventory_recommendations(self, sales_data: pd.DataFrame, 
                                        inventory_data: Dict, vendor: str = None) -> Dict:
        """
        Generate inventory recommendations based on sales patterns
        """
        # Find the item column in sales data
        item_column = None
        for col in ['SalesReceiptLineItemRefFullName', 'InvoiceLineItemRefFullName', 'ItemRefFullName']:
            if col in sales_data.columns:
                item_column = col
                break
        
        if item_column is None:
            return {"error": "No item column found in sales data"}
        
        if vendor:
            vendor_items = self._get_vendor_items(vendor)
            mask = sales_data[item_column].isin(vendor_items)
            sales_filtered = sales_data[mask].copy()
            inventory_filtered = {k: v for k, v in inventory_data.items() if v.get('vendor') == vendor}
        else:
            sales_filtered = sales_data.copy()
            inventory_filtered = inventory_data
        
        recommendations = []
        
        for item_name, item_data in inventory_filtered.items():
            item_sales = sales_filtered[sales_filtered['SalesReceiptLineItemRefFullName'] == item_name]
            
            if len(item_sales) == 0:
                continue
            
            # Calculate demand patterns
            demand_analysis = self._analyze_item_demand(item_sales, item_data)
            
            if demand_analysis:
                recommendations.append({
                    "item_name": item_name,
                    "current_stock": item_data.get('qty_on_hand', 0),
                    "reorder_point": item_data.get('reorder_point', 0),
                    "recommendation": demand_analysis['recommendation'],
                    "forecasted_demand": demand_analysis['forecasted_demand'],
                    "safety_stock": demand_analysis['safety_stock'],
                    "reorder_quantity": demand_analysis['reorder_quantity'],
                    "confidence": demand_analysis['confidence']
                })
        
        # Sort by priority (items needing attention)
        recommendations.sort(key=lambda x: x.get('confidence', 0), reverse=True)
        
        return {
            "total_items_analyzed": len(inventory_filtered),
            "recommendations": recommendations,
            "high_priority": [r for r in recommendations if r['recommendation'] == 'reorder_urgent'],
            "medium_priority": [r for r in recommendations if r['recommendation'] == 'reorder_soon'],
            "low_priority": [r for r in recommendations if r['recommendation'] == 'monitor']
        }
    
    def _get_vendor_items(self, vendor: str) -> List[str]:
        """Get items for a specific vendor"""
        try:
            # This would need to be implemented based on your inventory data structure
            # For now, we'll return an empty list and handle it in the calling method
            return []
        except Exception as e:
            logger.warning(f"Error getting vendor items: {e}")
            return []
    
    def _find_date_column(self, data: pd.DataFrame) -> Optional[str]:
        """Find the date column in the dataframe"""
        date_columns = [col for col in data.columns if 'Date' in col or 'TxnDate' in col]
        return date_columns[0] if date_columns else None
    
    def _calculate_trends(self, monthly_data: pd.DataFrame) -> Dict:
        """Calculate trend statistics"""
        if len(monthly_data) < 2:
            return {"error": "Insufficient data for trend analysis"}
        
        quantities = monthly_data['quantity'].values
        amounts = monthly_data['amount'].values
        
        # Calculate growth rates
        qty_growth = ((quantities[-1] - quantities[0]) / quantities[0]) * 100 if quantities[0] != 0 else 0
        amt_growth = ((amounts[-1] - amounts[0]) / amounts[0]) * 100 if amounts[0] != 0 else 0
        
        # Calculate volatility
        qty_volatility = np.std(quantities) / np.mean(quantities) if np.mean(quantities) != 0 else 0
        amt_volatility = np.std(amounts) / np.mean(amounts) if np.mean(amounts) != 0 else 0
        
        return {
            "quantity_growth_pct": qty_growth,
            "amount_growth_pct": amt_growth,
            "quantity_volatility": qty_volatility,
            "amount_volatility": amt_volatility,
            "trend_direction": "increasing" if qty_growth > 0 else "decreasing" if qty_growth < 0 else "stable"
        }
    
    def _generate_summary_stats(self, data: pd.DataFrame) -> Dict:
        """Generate summary statistics"""
        return {
            "total_quantity": data['quantity'].sum(),
            "total_amount": data['amount'].sum(),
            "avg_quantity": data['quantity'].mean(),
            "avg_amount": data['amount'].mean(),
            "unique_items": data['SalesReceiptLineItemRefFullName'].nunique(),
            "date_range": {
                "start": data.get('year', [None]).min(),
                "end": data.get('year', [None]).max()
            }
        }
    
    def _prepare_time_series_data(self, data: pd.DataFrame) -> pd.DataFrame:
        """Prepare time series data for forecasting"""
        try:
            logger.info(f"=== PREPARE TIME SERIES DEBUG ===")
            logger.info(f"Input data shape: {data.shape}")
            logger.info(f"Input data columns: {list(data.columns)}")
            logger.info(f"Input data head: {data.head()}")
            
            date_col = self._find_date_column(data)
            logger.info(f"Found date column: {date_col}")
            
            if date_col:
                data[date_col] = pd.to_datetime(data[date_col], errors='coerce')
                data = data.dropna(subset=[date_col])
                data['month'] = data[date_col].dt.to_period('M')
                logger.info(f"After date processing, data shape: {data.shape}")
            else:
                # If no date column found, try to create a dummy time series
                logger.warning("No date column found, creating dummy time series")
                data['month'] = pd.PeriodIndex(range(len(data)), freq='M')
            
            # Find quantity and amount columns
            quantity_col = None
            amount_col = None
            
            # Look for quantity columns
            for col in ['SalesReceiptLineQuantity', 'InvoiceLineQuantity', 'Quantity', 'Qty']:
                if col in data.columns:
                    quantity_col = col
                    logger.info(f"Found quantity column: {quantity_col}")
                    break
            
            # Look for amount columns
            for col in ['SalesReceiptLineAmount', 'InvoiceLineAmount', 'Amount', 'Total']:
                if col in data.columns:
                    amount_col = col
                    logger.info(f"Found amount column: {amount_col}")
                    break
            
            if quantity_col is None or amount_col is None:
                logger.warning(f"Could not find quantity or amount columns. Available columns: {list(data.columns)}")
                return pd.DataFrame()
            
            logger.info(f"Before aggregation, data shape: {data.shape}")
            logger.info(f"Month column sample: {data['month'].head()}")
            
            # Aggregate by month
            ts_data = data.groupby('month').agg({
                quantity_col: 'sum',
                amount_col: 'sum'
            }).reset_index()
            
            logger.info(f"After aggregation, ts_data shape: {ts_data.shape}")
            logger.info(f"ts_data columns: {list(ts_data.columns)}")
            logger.info(f"ts_data head: {ts_data.head()}")
            
            # Rename columns for consistency
            ts_data = ts_data.rename(columns={
                quantity_col: 'quantity',
                amount_col: 'amount'
            })
            
            ts_data['month'] = ts_data['month'].astype(str)
            ts_data = ts_data.sort_values('month')
            
            logger.info(f"Final ts_data shape: {ts_data.shape}")
            logger.info(f"Final ts_data columns: {list(ts_data.columns)}")
            logger.info(f"Final ts_data head: {ts_data.head()}")
            
            return ts_data
            
        except Exception as e:
            logger.error(f"Error preparing time series data: {e}")
            logger.error(f"Exception type: {type(e)}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")
            return pd.DataFrame()
    
    def _linear_forecast(self, ts_data: pd.DataFrame, periods: int) -> Dict:
        """Generate linear regression forecast"""
        if len(ts_data) < 2:
            return None
            
        X = np.arange(len(ts_data)).reshape(-1, 1)
        y_qty = ts_data['quantity'].values
        y_amt = ts_data['amount'].values
        
        # Fit models
        model_qty = LinearRegression()
        model_amt = LinearRegression()
        
        model_qty.fit(X, y_qty)
        model_amt.fit(X, y_amt)
        
        # Generate forecasts
        future_X = np.arange(len(ts_data), len(ts_data) + periods).reshape(-1, 1)
        forecast_qty = model_qty.predict(future_X)
        forecast_amt = model_amt.predict(future_X)
        
        # CRITICAL FIX: Convert monthly average to daily rate
        # The time series data is aggregated by month, so we need to convert to daily
        # Check if this is monthly data (typical monthly sales > 1)
        if np.mean(forecast_qty) > 1 and len(forecast_qty) > 0:
            # This appears to be monthly data, convert to daily rate
            # Use average days per month (30.44)
            days_per_month = 30.44
            forecast_qty = forecast_qty / days_per_month
            forecast_amt = forecast_amt / days_per_month
            print(f"DEBUG: Converted monthly average {np.mean(forecast_qty) * days_per_month:.2f} to daily rate {np.mean(forecast_qty):.3f}")
        
        return {
            "quantities": forecast_qty.tolist(),
            "amounts": forecast_amt.tolist(),
            "slope_qty": model_qty.coef_[0],
            "slope_amt": model_amt.coef_[0],
            "r_squared_qty": model_qty.score(X, y_qty),
            "r_squared_amt": model_amt.score(X, y_amt)
        }
    
    def _seasonal_forecast(self, ts_data: pd.DataFrame, periods: int) -> Dict:
        """Generate seasonal forecast using decomposition"""
        # Simple seasonal average method
        if len(ts_data) < 12:  # Need at least 12 months for seasonal analysis
            return {"error": "Insufficient data for seasonal analysis"}
        
        # Calculate seasonal averages
        seasonal_pattern = ts_data.groupby(ts_data['month'].str[-2:]).agg({
            'quantity': 'mean',
            'amount': 'mean'
        })
        
        # Generate forecast using seasonal pattern
        forecast_qty = []
        forecast_amt = []
        
        for i in range(periods):
            month_idx = i % 12
            forecast_qty.append(seasonal_pattern.iloc[month_idx]['quantity'])
            forecast_amt.append(seasonal_pattern.iloc[month_idx]['amount'])
        
        # CRITICAL FIX: Convert monthly average to daily rate
        # The time series data is aggregated by month, so we need to convert to daily
        # Check if this is monthly data (typical monthly sales > 1)
        if np.mean(forecast_qty) > 1 and len(forecast_qty) > 0:
            # This appears to be monthly data, convert to daily rate
            # Use average days per month (30.44)
            days_per_month = 30.44
            forecast_qty = [q / days_per_month for q in forecast_qty]
            forecast_amt = [a / days_per_month for a in forecast_amt]
            print(f"DEBUG: Converted monthly average {np.mean(forecast_qty) * days_per_month:.2f} to daily rate {np.mean(forecast_qty):.3f}")
        
        return {
            "quantities": forecast_qty,
            "amounts": forecast_amt,
            "seasonal_pattern": seasonal_pattern.to_dict('index')
        }
    
    def _moving_average_forecast(self, ts_data: pd.DataFrame, periods: int) -> Dict:
        """Generate moving average forecast"""
        window = min(6, len(ts_data) // 2)  # Adaptive window size
        
        if window < 2:
            return {"error": "Insufficient data for moving average"}
        
        # Calculate moving averages
        ma_qty = ts_data['quantity'].rolling(window=window).mean()
        ma_amt = ts_data['amount'].rolling(window=window).mean()
        
        # Use last moving average value for forecast
        last_ma_qty = ma_qty.iloc[-1]
        last_ma_amt = ma_amt.iloc[-1]
        
        # CRITICAL FIX: Convert monthly average to daily rate
        # The time series data is aggregated by month, so we need to convert to daily
        # Check if this is monthly data (typical monthly sales > 1)
        if last_ma_qty > 1 and len(ts_data) > 0:
            # This appears to be monthly data, convert to daily rate
            # Use average days per month (30.44)
            days_per_month = 30.44
            last_ma_qty = last_ma_qty / days_per_month
            last_ma_amt = last_ma_amt / days_per_month
            print(f"DEBUG: Converted monthly average {last_ma_qty * days_per_month:.2f} to daily rate {last_ma_qty:.3f}")
        
        forecast_qty = [last_ma_qty] * periods
        forecast_amt = [last_ma_amt] * periods
        
        return {
            "quantities": forecast_qty,
            "amounts": forecast_amt,
            "window_size": window,
            "last_ma_qty": last_ma_qty,
            "last_ma_amt": last_ma_amt
        }
    
    def _exponential_smoothing_forecast(self, ts_data: pd.DataFrame, periods: int) -> Dict:
        """Generate exponential smoothing forecast"""
        alpha = 0.3  # Smoothing parameter
        
        # Calculate exponential smoothing
        es_qty = [ts_data['quantity'].iloc[0]]
        es_amt = [ts_data['amount'].iloc[0]]
        
        for i in range(1, len(ts_data)):
            es_qty.append(alpha * ts_data['quantity'].iloc[i] + (1 - alpha) * es_qty[i-1])
            es_amt.append(alpha * ts_data['amount'].iloc[i] + (1 - alpha) * es_amt[i-1])
        
        # Generate forecast
        forecast_qty = [es_qty[-1]] * periods
        forecast_amt = [es_amt[-1]] * periods
        
        return {
            "quantities": forecast_qty,
            "amounts": forecast_amt,
            "alpha": alpha,
            "last_smoothed_qty": es_qty[-1],
            "last_smoothed_amt": es_amt[-1]
        }
    
    def _calculate_confidence_intervals(self, forecasts: Dict) -> Dict:
        """Calculate confidence intervals for forecasts"""
        confidence_intervals = {}
        
        for method, forecast in forecasts.items():
            if 'error' in forecast:
                continue
            
            # Simple confidence interval calculation
            qty_std = np.std(forecast['quantities']) if len(forecast['quantities']) > 1 else 0
            amt_std = np.std(forecast['amounts']) if len(forecast['amounts']) > 1 else 0
            
            confidence_intervals[method] = {
                "quantity_ci": [max(0, q - 1.96 * qty_std) for q in forecast['quantities']],
                "amount_ci": [max(0, a - 1.96 * amt_std) for a in forecast['amounts']],
                "std_qty": qty_std,
                "std_amt": amt_std
            }
        
        return confidence_intervals
    
    def _analyze_growth(self, monthly_data: pd.DataFrame) -> Dict:
        """Analyze growth patterns"""
        if len(monthly_data) < 2:
            return {"error": "Insufficient data for growth analysis"}
        
        quantities = monthly_data['quantity'].values
        amounts = monthly_data['amount'].values
        
        # Calculate month-over-month growth
        qty_growth_rates = []
        amt_growth_rates = []
        
        for i in range(1, len(quantities)):
            if quantities[i-1] != 0:
                qty_growth_rates.append((quantities[i] - quantities[i-1]) / quantities[i-1] * 100)
            if amounts[i-1] != 0:
                amt_growth_rates.append((amounts[i] - amounts[i-1]) / amounts[i-1] * 100)
        
        return {
            "avg_qty_growth_rate": np.mean(qty_growth_rates) if qty_growth_rates else 0,
            "avg_amt_growth_rate": np.mean(amt_growth_rates) if amt_growth_rates else 0,
            "growth_volatility": np.std(qty_growth_rates) if qty_growth_rates else 0,
            "positive_growth_months": sum(1 for rate in qty_growth_rates if rate > 0),
            "total_growth_months": len(qty_growth_rates)
        }
    
    def _analyze_item_demand(self, item_sales: pd.DataFrame, item_data: Dict) -> Optional[Dict]:
        """Analyze demand for a specific item"""
        if len(item_sales) == 0:
            return None
        
        # Calculate average monthly demand
        date_col = self._find_date_column(item_sales)
        if date_col:
            item_sales[date_col] = pd.to_datetime(item_sales[date_col], errors='coerce')
            item_sales = item_sales.dropna(subset=[date_col])
            item_sales['month'] = item_sales[date_col].dt.to_period('M')
        else:
            item_sales['month'] = item_sales['year'].astype(str)
        
        monthly_demand = item_sales.groupby('month')['quantity'].sum()
        avg_monthly_demand = monthly_demand.mean()
        demand_std = monthly_demand.std()
        
        # Calculate safety stock (2 standard deviations)
        safety_stock = 2 * demand_std
        
        # Calculate reorder point
        current_stock = item_data.get('qty_on_hand', 0)
        reorder_point = item_data.get('reorder_point', 0)
        
        # Determine recommendation
        if current_stock <= safety_stock:
            recommendation = "reorder_urgent"
        elif current_stock <= reorder_point:
            recommendation = "reorder_soon"
        else:
            recommendation = "monitor"
        
        # Calculate reorder quantity
        reorder_quantity = max(avg_monthly_demand * 2, item_data.get('min_lot', 1))
        
        return {
            "avg_monthly_demand": avg_monthly_demand,
            "demand_volatility": demand_std,
            "safety_stock": safety_stock,
            "recommendation": recommendation,
            "forecasted_demand": avg_monthly_demand * 3,  # 3-month forecast
            "reorder_quantity": reorder_quantity,
            "confidence": 1 - (demand_std / avg_monthly_demand) if avg_monthly_demand > 0 else 0
        }

if __name__ == "__main__":
    # Test the forecasting engine
    from data_manager import DataManager
    
    print("🚀 Testing Advanced Forecasting Engine")
    print("=" * 60)
    
    # Initialize data manager and forecast engine
    dm = DataManager()
    fe = ForecastEngine(dm)
    
    excel_file = "../New folder/Gridv95.xlsm"
    
    # Load historical data
    print("📊 Loading historical sales data...")
    sales_data = dm.load_sales_data_by_year_incremental(excel_file, start_year=2018, show_progress=False)
    
    if len(sales_data) > 0:
        print(f"✅ Loaded {len(sales_data):,} sales records")
        
        # Test trend analysis
        print("\n📈 Testing Trend Analysis...")
        trends = fe.analyze_sales_trends(sales_data)
        print(f"Trend Direction: {trends.get('trends', {}).get('trend_direction', 'Unknown')}")
        print(f"Quantity Growth: {trends.get('trends', {}).get('quantity_growth_pct', 0):.1f}%")
        print(f"Amount Growth: {trends.get('trends', {}).get('amount_growth_pct', 0):.1f}%")
        
        # Test forecasting
        print("\n🔮 Testing Forecasting...")
        forecast = fe.generate_forecast(sales_data, forecast_periods=6, method='all')
        print(f"Forecast Methods: {forecast.get('methods_used', [])}")
        print(f"Forecast Periods: {forecast.get('forecast_periods', 0)}")
        
        # Test vendor analysis
        vendors = dm.get_available_vendors(excel_file)
        if vendors:
            test_vendor = vendors[0]
            print(f"\n🏢 Testing Vendor Analysis for: {test_vendor}")
            vendor_analysis = fe.analyze_vendor_performance(sales_data, test_vendor)
            print(f"Total Sales: ${vendor_analysis.get('total_sales', 0):,.2f}")
            print(f"Unique Items: {vendor_analysis.get('unique_items', 0)}")
            print(f"Data Points: {vendor_analysis.get('data_points', 0)}")
        
        # Test inventory recommendations
        print("\n📦 Testing Inventory Recommendations...")
        inventory_data = dm.load_inventory_data_efficient(excel_file)
        recommendations = fe.generate_inventory_recommendations(sales_data, inventory_data)
        print(f"Items Analyzed: {recommendations.get('total_items_analyzed', 0)}")
        print(f"High Priority: {len(recommendations.get('high_priority', []))}")
        print(f"Medium Priority: {len(recommendations.get('medium_priority', []))}")
        print(f"Low Priority: {len(recommendations.get('low_priority', []))}")
    
    print("\n🎯 Forecasting engine test complete!") 


