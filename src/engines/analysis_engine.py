"""
Analysis Engine - Correlation Calculation Component

This module handles the analysis of stock price movements around song release dates,
calculating correlation scores and determining trend directions.
"""

import pandas as pd
from datetime import datetime, timedelta
from typing import Optional, Tuple
import logging
import numpy as np
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from models.data_models import CorrelationResult


class AnalysisEngine:
    """
    Engine for analyzing stock price correlations with song release events.
    
    This class calculates correlation scores by comparing stock price movements
    before and after song release dates.
    """
    
    def __init__(self):
        """Initialize the Analysis Engine."""
        self.logger = logging.getLogger(__name__)
    
    def calculate_correlation_score(
        self, 
        stock_data: pd.DataFrame, 
        release_date: datetime,
        analysis_window_days: int = 7
    ) -> Optional[CorrelationResult]:
        """
        Calculate the correlation score between song release and stock price movement.
        
        Args:
            stock_data: DataFrame with Date and Adj Close columns
            release_date: The song release date
            analysis_window_days: Number of days before and after to analyze (default: 7)
            
        Returns:
            CorrelationResult or None: Analysis result or None if insufficient data
        """
        if stock_data is None or stock_data.empty:
            self.logger.error("No stock data provided for correlation analysis")
            return None
        
        try:
            # Prepare data
            data = stock_data.copy()
            
            # Ensure Date column is datetime
            if not pd.api.types.is_datetime64_any_dtype(data['Date']):
                data['Date'] = pd.to_datetime(data['Date'])
            
            # Remove timezone info for consistent comparison
            data['Date'] = data['Date'].dt.tz_localize(None)
            release_date_naive = release_date.replace(tzinfo=None) if release_date.tzinfo else release_date
            
            # Sort by date
            data = data.sort_values('Date').reset_index(drop=True)
            
            # Define analysis windows
            before_start = release_date_naive - timedelta(days=analysis_window_days)
            before_end = release_date_naive
            after_start = release_date_naive
            after_end = release_date_naive + timedelta(days=analysis_window_days)
            
            # Filter data for before and after periods
            before_data = data[
                (data['Date'] >= before_start) & 
                (data['Date'] < before_end)
            ]['Adj Close']
            
            after_data = data[
                (data['Date'] > after_start) & 
                (data['Date'] <= after_end)
            ]['Adj Close']
            
            # Validate sufficient data
            if len(before_data) < 3 or len(after_data) < 3:
                self.logger.warning(f"Insufficient data for analysis: {len(before_data)} before, {len(after_data)} after")
                return None
            
            # Calculate averages
            before_avg = float(before_data.mean())
            after_avg = float(after_data.mean())
            
            # Calculate percentage change
            percentage_change = ((after_avg - before_avg) / before_avg) * 100
            
            # Determine trend direction
            trend_direction = self.determine_trend_direction(before_avg, after_avg)
            
            # Determine confidence level based on data quality
            confidence_level = self._calculate_confidence_level(before_data, after_data, percentage_change)
            
            result = CorrelationResult(
                percentage_change=percentage_change,
                trend_direction=trend_direction,
                before_period_avg=before_avg,
                after_period_avg=after_avg,
                confidence_level=confidence_level
            )
            
            if result.validate():
                self.logger.info(f"Correlation analysis successful: {percentage_change:.2f}% change")
                return result
            else:
                self.logger.error("Generated correlation result failed validation")
                return None
                
        except Exception as e:
            self.logger.error(f"Correlation calculation failed: {str(e)}")
            return None
    
    def determine_trend_direction(self, before_avg: float, after_avg: float) -> str:
        """
        Determine the trend direction based on before and after averages.
        
        Args:
            before_avg: Average price before release
            after_avg: Average price after release
            
        Returns:
            str: "up" if price increased, "down" if decreased
        """
        return "up" if after_avg > before_avg else "down"
    
    def validate_analysis_window(
        self, 
        stock_data: pd.DataFrame, 
        release_date: datetime,
        required_days: int = 7
    ) -> bool:
        """
        Validate that we have sufficient data for analysis around the release date.
        
        Args:
            stock_data: The stock data DataFrame
            release_date: The song release date
            required_days: Minimum number of days needed before and after
            
        Returns:
            bool: True if sufficient data exists, False otherwise
        """
        if stock_data is None or stock_data.empty:
            return False
        
        try:
            data = stock_data.copy()
            
            # Ensure Date column is datetime
            if not pd.api.types.is_datetime64_any_dtype(data['Date']):
                data['Date'] = pd.to_datetime(data['Date'])
            
            # Remove timezone info
            data['Date'] = data['Date'].dt.tz_localize(None)
            release_date_naive = release_date.replace(tzinfo=None) if release_date.tzinfo else release_date
            
            # Check data coverage
            before_start = release_date_naive - timedelta(days=required_days)
            after_end = release_date_naive + timedelta(days=required_days)
            
            before_data = data[data['Date'] < release_date_naive]
            after_data = data[data['Date'] > release_date_naive]
            
            # Check if we have data in the required windows
            has_before = len(before_data[before_data['Date'] >= before_start]) >= 3
            has_after = len(after_data[after_data['Date'] <= after_end]) >= 3
            
            return has_before and has_after
            
        except Exception as e:
            self.logger.error(f"Analysis window validation failed: {str(e)}")
            return False
    
    def _calculate_confidence_level(
        self, 
        before_data: pd.Series, 
        after_data: pd.Series, 
        percentage_change: float
    ) -> str:
        """
        Calculate confidence level based on data quality and change magnitude.
        
        Args:
            before_data: Price data before release
            after_data: Price data after release
            percentage_change: Calculated percentage change
            
        Returns:
            str: "high", "medium", or "low" confidence level
        """
        try:
            # Factor 1: Data quantity
            data_points = len(before_data) + len(after_data)
            
            # Factor 2: Data consistency (low volatility = higher confidence)
            before_volatility = before_data.std() / before_data.mean() if before_data.mean() > 0 else 1.0
            after_volatility = after_data.std() / after_data.mean() if after_data.mean() > 0 else 1.0
            avg_volatility = (before_volatility + after_volatility) / 2
            
            # Factor 3: Magnitude of change
            change_magnitude = abs(percentage_change)
            
            # Calculate confidence score
            confidence_score = 0
            
            # Data quantity scoring (0-40 points)
            if data_points >= 14:  # 7 days before + 7 days after
                confidence_score += 40
            elif data_points >= 10:
                confidence_score += 30
            elif data_points >= 6:
                confidence_score += 20
            else:
                confidence_score += 10
            
            # Volatility scoring (0-30 points) - lower volatility = higher confidence
            if avg_volatility < 0.02:  # Less than 2% daily volatility
                confidence_score += 30
            elif avg_volatility < 0.05:  # Less than 5% daily volatility
                confidence_score += 20
            elif avg_volatility < 0.10:  # Less than 10% daily volatility
                confidence_score += 10
            else:
                confidence_score += 5
            
            # Change magnitude scoring (0-30 points)
            if change_magnitude > 10:  # More than 10% change
                confidence_score += 30
            elif change_magnitude > 5:  # More than 5% change
                confidence_score += 20
            elif change_magnitude > 2:  # More than 2% change
                confidence_score += 15
            elif change_magnitude > 1:  # More than 1% change
                confidence_score += 10
            else:
                confidence_score += 5
            
            # Determine confidence level
            if confidence_score >= 80:
                return "high"
            elif confidence_score >= 60:
                return "medium"
            else:
                return "low"
                
        except Exception as e:
            self.logger.warning(f"Confidence calculation failed: {str(e)}")
            return "low"
    
    def get_detailed_analysis(
        self, 
        stock_data: pd.DataFrame, 
        release_date: datetime,
        analysis_window_days: int = 7
    ) -> Optional[dict]:
        """
        Get detailed analysis including daily price movements and statistics.
        
        Args:
            stock_data: DataFrame with Date and Adj Close columns
            release_date: The song release date
            analysis_window_days: Number of days before and after to analyze
            
        Returns:
            dict or None: Detailed analysis results or None if insufficient data
        """
        correlation_result = self.calculate_correlation_score(stock_data, release_date, analysis_window_days)
        
        if correlation_result is None:
            return None
        
        try:
            data = stock_data.copy()
            data['Date'] = pd.to_datetime(data['Date']).dt.tz_localize(None)
            release_date_naive = release_date.replace(tzinfo=None) if release_date.tzinfo else release_date
            
            # Calculate daily returns
            data = data.sort_values('Date').reset_index(drop=True)
            data['daily_return'] = data['Adj Close'].pct_change() * 100
            
            # Split into before and after periods
            before_data = data[data['Date'] < release_date_naive]
            after_data = data[data['Date'] > release_date_naive]
            
            # Calculate additional statistics
            before_volatility = before_data['daily_return'].std() if len(before_data) > 1 else 0
            after_volatility = after_data['daily_return'].std() if len(after_data) > 1 else 0
            
            before_max = before_data['Adj Close'].max() if len(before_data) > 0 else 0
            before_min = before_data['Adj Close'].min() if len(before_data) > 0 else 0
            after_max = after_data['Adj Close'].max() if len(after_data) > 0 else 0
            after_min = after_data['Adj Close'].min() if len(after_data) > 0 else 0
            
            detailed_analysis = {
                'correlation_result': correlation_result,
                'before_period': {
                    'avg_price': correlation_result.before_period_avg,
                    'max_price': before_max,
                    'min_price': before_min,
                    'volatility': before_volatility,
                    'data_points': len(before_data)
                },
                'after_period': {
                    'avg_price': correlation_result.after_period_avg,
                    'max_price': after_max,
                    'min_price': after_min,
                    'volatility': after_volatility,
                    'data_points': len(after_data)
                },
                'analysis_metadata': {
                    'release_date': release_date_naive,
                    'analysis_window_days': analysis_window_days,
                    'total_data_points': len(data),
                    'confidence_level': correlation_result.confidence_level
                }
            }
            
            return detailed_analysis
            
        except Exception as e:
            self.logger.error(f"Detailed analysis failed: {str(e)}")
            return None