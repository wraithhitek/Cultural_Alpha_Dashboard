"""
Data models for the Cultural Alpha Dashboard

This module defines the core data structures used throughout the application
for representing drop events, stock data, and correlation results.
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class DropEvent:
    """
    Represents a brand-drop event where a song mentions a specific brand.
    
    Attributes:
        id: Unique identifier for the event
        song_title: Name of the song
        artist: Artist or group name
        brand_name: Name of the brand mentioned
        stock_ticker: Stock ticker symbol for the brand's company
        release_date: Date when the song was released
        description: Brief description of the event
    """
    id: str
    song_title: str
    artist: str
    brand_name: str
    stock_ticker: str
    release_date: datetime
    description: str
    
    def validate(self) -> bool:
        """
        Validate that all required fields are present and properly formatted.
        
        Returns:
            bool: True if the drop event is valid, False otherwise
        """
        if not all([self.id, self.song_title, self.artist, self.brand_name, self.stock_ticker]):
            return False
        
        if not isinstance(self.release_date, datetime):
            return False
            
        # Stock ticker should be uppercase and contain only letters
        if not self.stock_ticker.isupper() or not self.stock_ticker.isalpha():
            return False
            
        return True
    
    def __str__(self) -> str:
        """String representation for display purposes"""
        return f"{self.song_title} by {self.artist} → {self.brand_name} ({self.stock_ticker})"


@dataclass
class StockDataPoint:
    """
    Represents a single stock price data point.
    
    Attributes:
        date: Trading date
        adjusted_close: Adjusted closing price
        ticker: Stock ticker symbol
    """
    date: datetime
    adjusted_close: float
    ticker: str
    
    def validate(self) -> bool:
        """
        Validate the stock data point.
        
        Returns:
            bool: True if valid, False otherwise
        """
        if not isinstance(self.date, datetime):
            return False
            
        if not isinstance(self.adjusted_close, (int, float)) or self.adjusted_close <= 0:
            return False
            
        if not self.ticker or not isinstance(self.ticker, str):
            return False
            
        return True


@dataclass
class CorrelationResult:
    """
    Represents the correlation analysis result for a drop event.
    
    Attributes:
        percentage_change: Percentage change in stock price (7 days after vs 7 days before)
        trend_direction: Direction of the trend ("up" or "down")
        before_period_avg: Average price in the 7 days before release
        after_period_avg: Average price in the 7 days after release
        confidence_level: Confidence level of the analysis ("high", "medium", "low")
    """
    percentage_change: float
    trend_direction: str
    before_period_avg: float
    after_period_avg: float
    confidence_level: str
    
    def validate(self) -> bool:
        """
        Validate the correlation result.
        
        Returns:
            bool: True if valid, False otherwise
        """
        if not isinstance(self.percentage_change, (int, float)):
            return False
            
        if self.trend_direction not in ["up", "down"]:
            return False
            
        if not isinstance(self.before_period_avg, (int, float)) or self.before_period_avg <= 0:
            return False
            
        if not isinstance(self.after_period_avg, (int, float)) or self.after_period_avg <= 0:
            return False
            
        if self.confidence_level not in ["high", "medium", "low"]:
            return False
            
        return True
    
    def get_color(self) -> str:
        """
        Get the color for displaying the correlation result.
        
        Returns:
            str: "green" for positive change, "red" for negative change
        """
        return "green" if self.percentage_change > 0 else "red"
    
    def format_percentage(self) -> str:
        """
        Format the percentage change for display.
        
        Returns:
            str: Formatted percentage string with sign
        """
        sign = "+" if self.percentage_change > 0 else ""
        return f"{sign}{self.percentage_change:.2f}%"