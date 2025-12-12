"""
Market Weaver Engine - Stock Data Fetching Component

This module handles fetching stock market data using yfinance,
with proper error handling and data validation.
"""

import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
from typing import Optional, Tuple, List
import logging
import time
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from models.data_models import StockDataPoint


class MarketWeaverEngine:
    """
    Engine for fetching and processing stock market data.
    
    This class handles all interactions with yfinance to retrieve
    stock price data for analysis around song release dates.
    """
    
    def __init__(self, retry_attempts: int = 3, retry_delay: float = 1.0):
        """
        Initialize the Market Weaver Engine.
        
        Args:
            retry_attempts: Number of retry attempts for failed requests
            retry_delay: Delay between retry attempts in seconds
        """
        self.retry_attempts = retry_attempts
        self.retry_delay = retry_delay
        self.logger = logging.getLogger(__name__)
    
    def fetch_stock_data(
        self, 
        ticker: str, 
        release_date: datetime, 
        window_days: int = 30
    ) -> Optional[pd.DataFrame]:
        """
        Fetch stock data for a specified time window around a release date.
        
        Args:
            ticker: Stock ticker symbol (e.g., 'NKE', 'AAPL')
            release_date: The song release date (center of analysis window)
            window_days: Number of days before and after release date (default: 30)
            
        Returns:
            pd.DataFrame or None: Stock data with Date and Adj Close columns,
                                 or None if data could not be retrieved
        """
        # Calculate date range
        start_date = release_date - timedelta(days=window_days)
        end_date = release_date + timedelta(days=window_days + 1)  # +1 to include end date
        
        for attempt in range(self.retry_attempts):
            try:
                self.logger.info(f"Fetching data for {ticker} from {start_date.date()} to {end_date.date()} (attempt {attempt + 1})")
                
                # Create yfinance ticker object
                stock = yf.Ticker(ticker)
                
                # Fetch historical data
                data = stock.history(
                    start=start_date.strftime('%Y-%m-%d'),
                    end=end_date.strftime('%Y-%m-%d'),
                    auto_adjust=True,
                    back_adjust=True
                )
                
                if data.empty:
                    self.logger.warning(f"No data returned for ticker {ticker}")
                    if attempt < self.retry_attempts - 1:
                        time.sleep(self.retry_delay)
                        continue
                    return None
                
                # Clean and prepare data
                data = data.reset_index()
                data = data[['Date', 'Close']].copy()
                data.columns = ['Date', 'Adj Close']
                
                # Convert Date column to datetime if it's not already
                if not pd.api.types.is_datetime64_any_dtype(data['Date']):
                    data['Date'] = pd.to_datetime(data['Date'])
                
                # Validate and adapt the data
                validated_data = self.validate_and_adapt_data(data, release_date, window_days)
                
                if validated_data is None:
                    self.logger.warning(f"Data validation/adaptation failed for {ticker} around {release_date.date()}")
                    if attempt < self.retry_attempts - 1:
                        time.sleep(self.retry_delay)
                        continue
                    return None
                
                self.logger.info(f"Successfully fetched and validated {len(validated_data)} data points for {ticker}")
                return validated_data
                
            except Exception as e:
                error_msg = self.handle_data_errors(e)
                self.logger.error(f"Attempt {attempt + 1} failed for {ticker}: {error_msg}")
                
                if attempt < self.retry_attempts - 1:
                    time.sleep(self.retry_delay * (attempt + 1))  # Exponential backoff
                else:
                    self.logger.error(f"All {self.retry_attempts} attempts failed for {ticker}")
                    return None
        
        return None
    
    def validate_data_completeness(self, data: pd.DataFrame, release_date: datetime) -> bool:
        """
        Validate that the fetched data is complete and includes the release date period.
        
        Args:
            data: The fetched stock data DataFrame
            release_date: The song release date to validate against
            
        Returns:
            bool: True if data is complete and valid, False otherwise
        """
        if data is None or data.empty:
            return False
        
        # Check required columns
        if not all(col in data.columns for col in ['Date', 'Adj Close']):
            return False
        
        # Check for valid price data
        if data['Adj Close'].isna().all() or (data['Adj Close'] <= 0).any():
            return False
        
        # Check date range coverage
        data_start = data['Date'].min()
        data_end = data['Date'].max()
        
        # Convert to naive datetime if needed for comparison
        if hasattr(data_start, 'tz_localize'):
            data_start = data_start.tz_localize(None) if data_start.tz is not None else data_start
        if hasattr(data_end, 'tz_localize'):
            data_end = data_end.tz_localize(None) if data_end.tz is not None else data_end
        
        # We should have data reasonably close to the release date
        # Allow for weekends and holidays by checking within a week
        release_window_start = release_date - timedelta(days=7)
        release_window_end = release_date + timedelta(days=7)
        
        has_before_data = data_start <= release_window_start
        has_after_data = data_end >= release_window_end
        
        return has_before_data and has_after_data
    
    def handle_data_errors(self, error: Exception) -> str:
        """
        Handle and categorize data fetching errors.
        
        Args:
            error: The exception that occurred
            
        Returns:
            str: User-friendly error message
        """
        error_str = str(error).lower()
        
        if "network" in error_str or "connection" in error_str or "timeout" in error_str:
            return "Network connectivity issue. Please check your internet connection and try again."
        
        elif "invalid" in error_str or "not found" in error_str or "404" in error_str:
            return "Invalid stock ticker or ticker not found. Please verify the ticker symbol."
        
        elif "rate limit" in error_str or "too many requests" in error_str:
            return "Rate limit exceeded. Please wait a moment and try again."
        
        elif "service unavailable" in error_str or "503" in error_str:
            return "Yahoo Finance service is temporarily unavailable. Please try again later."
        
        else:
            return f"Data fetching error: {str(error)}"
    
    def get_stock_data_points(self, data: pd.DataFrame, ticker: str) -> List[StockDataPoint]:
        """
        Convert DataFrame to list of StockDataPoint objects.
        
        Args:
            data: Stock data DataFrame
            ticker: Stock ticker symbol
            
        Returns:
            List[StockDataPoint]: List of stock data points
        """
        if data is None or data.empty:
            return []
        
        stock_points = []
        for _, row in data.iterrows():
            point = StockDataPoint(
                date=row['Date'].to_pydatetime() if hasattr(row['Date'], 'to_pydatetime') else row['Date'],
                adjusted_close=float(row['Adj Close']),
                ticker=ticker
            )
            if point.validate():
                stock_points.append(point)
        
        return stock_points
    
    def check_market_hours(self, date: datetime) -> bool:
        """
        Check if a given date falls on a trading day (rough approximation).
        
        Args:
            date: Date to check
            
        Returns:
            bool: True if likely a trading day, False otherwise
        """
        # Simple check for weekends (markets are closed)
        # This is a basic approximation - doesn't account for holidays
        return date.weekday() < 5  # Monday = 0, Friday = 4
    
    def get_trading_days_around_date(self, center_date: datetime, window_days: int = 7) -> Tuple[datetime, datetime]:
        """
        Get the trading day range around a center date, accounting for weekends.
        
        Args:
            center_date: The center date (e.g., song release date)
            window_days: Number of trading days before and after
            
        Returns:
            Tuple[datetime, datetime]: Start and end dates for analysis
        """
        # Simple implementation - extend window to account for weekends
        # In a production system, this would use a proper trading calendar
        extended_window = int(window_days * 1.4)  # Add ~40% for weekends/holidays
        
        start_date = center_date - timedelta(days=extended_window)
        end_date = center_date + timedelta(days=extended_window)
        
        return start_date, end_date
    
    def adapt_data_window(self, data: pd.DataFrame, release_date: datetime, min_days_required: int = 7) -> pd.DataFrame:
        """
        Adapt the data window when there are gaps or insufficient data.
        
        Args:
            data: The original stock data DataFrame
            release_date: The song release date
            min_days_required: Minimum number of trading days needed before and after release
            
        Returns:
            pd.DataFrame: Adapted data with filled gaps where possible
        """
        if data is None or data.empty:
            return data
        
        # Sort data by date to ensure proper ordering
        data = data.sort_values('Date').reset_index(drop=True)
        
        # Convert dates to datetime if needed
        if not pd.api.types.is_datetime64_any_dtype(data['Date']):
            data['Date'] = pd.to_datetime(data['Date'])
        
        # Remove timezone info for consistent comparison
        data['Date'] = data['Date'].dt.tz_localize(None)
        
        # Find the closest trading day to the release date
        release_date_naive = release_date.replace(tzinfo=None) if release_date.tzinfo else release_date
        
        # Calculate days difference from release date
        data['days_from_release'] = (data['Date'] - release_date_naive).dt.days
        
        # Separate data into before and after release
        before_data = data[data['days_from_release'] <= 0].copy()
        after_data = data[data['days_from_release'] > 0].copy()
        
        # Check if we have sufficient data before and after
        before_sufficient = len(before_data) >= min_days_required
        after_sufficient = len(after_data) >= min_days_required
        
        if before_sufficient and after_sufficient:
            # We have enough data, return as is
            return data.drop('days_from_release', axis=1)
        
        # If insufficient data, try to extend the window
        self.logger.warning(f"Insufficient data around release date {release_date_naive.date()}")
        self.logger.warning(f"Before: {len(before_data)} days, After: {len(after_data)} days")
        
        # For now, return what we have - in a production system, 
        # we might fetch additional data with a larger window
        return data.drop('days_from_release', axis=1)
    
    def fill_missing_weekends(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Fill missing weekend data by forward-filling the last trading day price.
        
        Args:
            data: Stock data DataFrame with potential weekend gaps
            
        Returns:
            pd.DataFrame: Data with weekend gaps filled
        """
        if data is None or data.empty:
            return data
        
        # Create a copy to avoid modifying the original
        filled_data = data.copy()
        
        # Sort by date
        filled_data = filled_data.sort_values('Date').reset_index(drop=True)
        
        # Create a complete date range from start to end
        start_date = filled_data['Date'].min()
        end_date = filled_data['Date'].max()
        
        # Generate all dates in the range
        all_dates = pd.date_range(start=start_date, end=end_date, freq='D')
        
        # Create a DataFrame with all dates
        complete_df = pd.DataFrame({'Date': all_dates})
        
        # Merge with existing data
        merged_data = complete_df.merge(filled_data, on='Date', how='left')
        
        # Forward fill the prices for missing dates (weekends/holidays)
        merged_data['Adj Close'] = merged_data['Adj Close'].fillna(method='ffill')
        
        # Remove any rows that still have NaN (at the beginning)
        merged_data = merged_data.dropna()
        
        return merged_data
    
    def validate_and_adapt_data(self, data: pd.DataFrame, release_date: datetime, window_days: int = 30) -> Optional[pd.DataFrame]:
        """
        Comprehensive validation and adaptation of stock data.
        
        Args:
            data: Raw stock data from yfinance
            release_date: Song release date
            window_days: Expected window size in days
            
        Returns:
            pd.DataFrame or None: Validated and adapted data, or None if unusable
        """
        if data is None or data.empty:
            self.logger.error("No data provided for validation")
            return None
        
        try:
            # Step 1: Basic data cleaning
            cleaned_data = data.copy()
            
            # Remove any rows with invalid prices
            cleaned_data = cleaned_data[cleaned_data['Adj Close'] > 0]
            cleaned_data = cleaned_data.dropna(subset=['Adj Close'])
            
            if cleaned_data.empty:
                self.logger.error("No valid price data after cleaning")
                return None
            
            # Step 2: Adapt window for missing data
            adapted_data = self.adapt_data_window(cleaned_data, release_date, min_days_required=5)
            
            # Step 3: Fill weekend gaps if needed (optional enhancement)
            # filled_data = self.fill_missing_weekends(adapted_data)
            
            # Step 4: Final validation
            if len(adapted_data) < 10:  # Minimum viable dataset
                self.logger.warning(f"Dataset too small: {len(adapted_data)} points")
                return None
            
            self.logger.info(f"Data validation successful: {len(adapted_data)} data points")
            return adapted_data
            
        except Exception as e:
            self.logger.error(f"Data validation failed: {str(e)}")
            return None