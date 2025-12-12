"""
Cache Manager

This module provides caching functionality for the Cultural Alpha dashboard
to improve performance and reduce API calls.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, Union
import hashlib
import pickle
import logging
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from config.app_config import config
from models.data_models import CorrelationResult


class CacheManager:
    """
    Cache manager for storing and retrieving analysis results.
    
    This class provides intelligent caching of stock data, analysis results,
    and chart figures to improve application performance.
    """
    
    def __init__(self):
        """Initialize the Cache Manager."""
        self.logger = logging.getLogger(__name__)
        self.cache_enabled = config.is_cache_enabled()
        
        # Initialize session state cache if not exists
        if 'analysis_cache' not in st.session_state:
            st.session_state.analysis_cache = {}
        
        if 'stock_data_cache' not in st.session_state:
            st.session_state.stock_data_cache = {}
        
        if 'chart_cache' not in st.session_state:
            st.session_state.chart_cache = {}
    
    def _generate_cache_key(self, *args) -> str:
        """
        Generate a unique cache key from arguments.
        
        Args:
            *args: Arguments to include in the cache key
            
        Returns:
            str: Unique cache key
        """
        # Convert arguments to string and create hash
        key_string = "_".join(str(arg) for arg in args)
        return hashlib.md5(key_string.encode()).hexdigest()[:16]
    
    def _is_cache_expired(self, timestamp: datetime) -> bool:
        """
        Check if a cache entry has expired.
        
        Args:
            timestamp: Cache entry timestamp
            
        Returns:
            bool: True if cache has expired
        """
        if not self.cache_enabled:
            return True
        
        expiry_time = timestamp + timedelta(seconds=config.cache.cache_ttl_seconds)
        return datetime.now() > expiry_time
    
    def _cleanup_expired_cache(self, cache_dict: Dict[str, Any]) -> None:
        """
        Remove expired entries from a cache dictionary.
        
        Args:
            cache_dict: Cache dictionary to clean up
        """
        expired_keys = []
        
        for key, value in cache_dict.items():
            if isinstance(value, dict) and 'timestamp' in value:
                if self._is_cache_expired(value['timestamp']):
                    expired_keys.append(key)
        
        for key in expired_keys:
            del cache_dict[key]
            self.logger.debug(f"Removed expired cache entry: {key}")
    
    def cache_stock_data(
        self, 
        ticker: str, 
        release_date: datetime, 
        window_days: int,
        stock_data: pd.DataFrame
    ) -> None:
        """
        Cache stock data for future use.
        
        Args:
            ticker: Stock ticker symbol
            release_date: Song release date
            window_days: Analysis window in days
            stock_data: Stock data DataFrame to cache
        """
        if not self.cache_enabled:
            return
        
        cache_key = self._generate_cache_key(ticker, release_date.isoformat(), window_days)
        
        # Clean up expired entries first
        self._cleanup_expired_cache(st.session_state.stock_data_cache)
        
        # Check cache size limit
        if len(st.session_state.stock_data_cache) >= config.cache.max_cache_size:
            # Remove oldest entry
            oldest_key = min(
                st.session_state.stock_data_cache.keys(),
                key=lambda k: st.session_state.stock_data_cache[k]['timestamp']
            )
            del st.session_state.stock_data_cache[oldest_key]
            self.logger.debug(f"Removed oldest cache entry: {oldest_key}")
        
        # Store in cache
        st.session_state.stock_data_cache[cache_key] = {
            'data': stock_data.copy(),
            'timestamp': datetime.now(),
            'ticker': ticker,
            'release_date': release_date,
            'window_days': window_days
        }
        
        self.logger.info(f"Cached stock data for {ticker}")
    
    def get_cached_stock_data(
        self, 
        ticker: str, 
        release_date: datetime, 
        window_days: int
    ) -> Optional[pd.DataFrame]:
        """
        Retrieve cached stock data if available and not expired.
        
        Args:
            ticker: Stock ticker symbol
            release_date: Song release date
            window_days: Analysis window in days
            
        Returns:
            pd.DataFrame or None: Cached stock data or None if not available
        """
        if not self.cache_enabled:
            return None
        
        cache_key = self._generate_cache_key(ticker, release_date.isoformat(), window_days)
        
        if cache_key in st.session_state.stock_data_cache:
            cache_entry = st.session_state.stock_data_cache[cache_key]
            
            if not self._is_cache_expired(cache_entry['timestamp']):
                self.logger.info(f"Retrieved cached stock data for {ticker}")
                return cache_entry['data'].copy()
            else:
                # Remove expired entry
                del st.session_state.stock_data_cache[cache_key]
                self.logger.debug(f"Removed expired stock data cache for {ticker}")
        
        return None
    
    def cache_analysis_result(
        self, 
        event_id: str, 
        analysis_window: int,
        correlation_result: CorrelationResult,
        detailed_analysis: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Cache analysis results for future use.
        
        Args:
            event_id: Drop event identifier
            analysis_window: Analysis window in days
            correlation_result: Correlation analysis result
            detailed_analysis: Optional detailed analysis data
        """
        if not self.cache_enabled:
            return
        
        cache_key = config.get_cache_key(event_id, analysis_window)
        
        # Clean up expired entries first
        self._cleanup_expired_cache(st.session_state.analysis_cache)
        
        # Check cache size limit
        if len(st.session_state.analysis_cache) >= config.cache.max_cache_size:
            # Remove oldest entry
            oldest_key = min(
                st.session_state.analysis_cache.keys(),
                key=lambda k: st.session_state.analysis_cache[k]['timestamp']
            )
            del st.session_state.analysis_cache[oldest_key]
            self.logger.debug(f"Removed oldest analysis cache entry: {oldest_key}")
        
        # Store in cache
        st.session_state.analysis_cache[cache_key] = {
            'correlation_result': correlation_result,
            'detailed_analysis': detailed_analysis,
            'timestamp': datetime.now(),
            'event_id': event_id,
            'analysis_window': analysis_window
        }
        
        self.logger.info(f"Cached analysis result for event {event_id}")
    
    def get_cached_analysis_result(
        self, 
        event_id: str, 
        analysis_window: int
    ) -> Optional[Dict[str, Any]]:
        """
        Retrieve cached analysis results if available and not expired.
        
        Args:
            event_id: Drop event identifier
            analysis_window: Analysis window in days
            
        Returns:
            Dict[str, Any] or None: Cached analysis results or None if not available
        """
        if not self.cache_enabled:
            return None
        
        cache_key = config.get_cache_key(event_id, analysis_window)
        
        if cache_key in st.session_state.analysis_cache:
            cache_entry = st.session_state.analysis_cache[cache_key]
            
            if not self._is_cache_expired(cache_entry['timestamp']):
                self.logger.info(f"Retrieved cached analysis for event {event_id}")
                return {
                    'correlation_result': cache_entry['correlation_result'],
                    'detailed_analysis': cache_entry['detailed_analysis'],
                    'timestamp': cache_entry['timestamp']
                }
            else:
                # Remove expired entry
                del st.session_state.analysis_cache[cache_key]
                self.logger.debug(f"Removed expired analysis cache for event {event_id}")
        
        return None
    
    def cache_chart_figure(
        self, 
        event_id: str, 
        analysis_window: int,
        chart_figure: go.Figure
    ) -> None:
        """
        Cache chart figures for future use.
        
        Args:
            event_id: Drop event identifier
            analysis_window: Analysis window in days
            chart_figure: Plotly figure to cache
        """
        if not self.cache_enabled or not config.cache.enable_chart_cache:
            return
        
        cache_key = self._generate_cache_key(event_id, analysis_window, "chart")
        
        # Clean up expired entries first
        self._cleanup_expired_cache(st.session_state.chart_cache)
        
        # Check cache size limit
        if len(st.session_state.chart_cache) >= config.cache.max_cache_size:
            # Remove oldest entry
            oldest_key = min(
                st.session_state.chart_cache.keys(),
                key=lambda k: st.session_state.chart_cache[k]['timestamp']
            )
            del st.session_state.chart_cache[oldest_key]
            self.logger.debug(f"Removed oldest chart cache entry: {oldest_key}")
        
        # Store in cache (serialize the figure)
        st.session_state.chart_cache[cache_key] = {
            'figure': chart_figure,
            'timestamp': datetime.now(),
            'event_id': event_id,
            'analysis_window': analysis_window
        }
        
        self.logger.info(f"Cached chart figure for event {event_id}")
    
    def get_cached_chart_figure(
        self, 
        event_id: str, 
        analysis_window: int
    ) -> Optional[go.Figure]:
        """
        Retrieve cached chart figure if available and not expired.
        
        Args:
            event_id: Drop event identifier
            analysis_window: Analysis window in days
            
        Returns:
            go.Figure or None: Cached chart figure or None if not available
        """
        if not self.cache_enabled or not config.cache.enable_chart_cache:
            return None
        
        cache_key = self._generate_cache_key(event_id, analysis_window, "chart")
        
        if cache_key in st.session_state.chart_cache:
            cache_entry = st.session_state.chart_cache[cache_key]
            
            if not self._is_cache_expired(cache_entry['timestamp']):
                self.logger.info(f"Retrieved cached chart for event {event_id}")
                return cache_entry['figure']
            else:
                # Remove expired entry
                del st.session_state.chart_cache[cache_key]
                self.logger.debug(f"Removed expired chart cache for event {event_id}")
        
        return None
    
    def clear_cache(self, cache_type: str = "all") -> None:
        """
        Clear cached data.
        
        Args:
            cache_type: Type of cache to clear ("all", "stock", "analysis", "chart")
        """
        if cache_type in ["all", "stock"]:
            st.session_state.stock_data_cache.clear()
            self.logger.info("Cleared stock data cache")
        
        if cache_type in ["all", "analysis"]:
            st.session_state.analysis_cache.clear()
            self.logger.info("Cleared analysis cache")
        
        if cache_type in ["all", "chart"]:
            st.session_state.chart_cache.clear()
            self.logger.info("Cleared chart cache")
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """
        Get cache statistics for monitoring.
        
        Returns:
            Dict[str, Any]: Cache statistics
        """
        # Clean up expired entries first
        self._cleanup_expired_cache(st.session_state.stock_data_cache)
        self._cleanup_expired_cache(st.session_state.analysis_cache)
        self._cleanup_expired_cache(st.session_state.chart_cache)
        
        return {
            "cache_enabled": self.cache_enabled,
            "stock_data_entries": len(st.session_state.stock_data_cache),
            "analysis_entries": len(st.session_state.analysis_cache),
            "chart_entries": len(st.session_state.chart_cache),
            "total_entries": (
                len(st.session_state.stock_data_cache) +
                len(st.session_state.analysis_cache) +
                len(st.session_state.chart_cache)
            ),
            "max_cache_size": config.cache.max_cache_size,
            "cache_ttl_seconds": config.cache.cache_ttl_seconds
        }


# Global cache manager instance
cache_manager = CacheManager()