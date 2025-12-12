"""
Application Configuration

This module contains configuration settings and optimization parameters
for the Cultural Alpha dashboard.
"""

import os
from dataclasses import dataclass
from typing import Dict, Any, Optional


@dataclass
class CacheConfig:
    """Configuration for caching settings."""
    enable_data_cache: bool = True
    cache_ttl_seconds: int = 3600  # 1 hour
    max_cache_size: int = 100  # Maximum number of cached analyses
    enable_chart_cache: bool = True


@dataclass
class DataConfig:
    """Configuration for data fetching and processing."""
    default_analysis_window: int = 7  # days
    default_fetch_window: int = 30  # days
    max_retry_attempts: int = 3
    retry_delay_seconds: float = 1.0
    request_timeout_seconds: int = 30


@dataclass
class UIConfig:
    """Configuration for UI components and styling."""
    chart_height: int = 500
    chart_width: Optional[int] = None  # Auto-width
    sidebar_width: int = 300
    enable_dark_theme: bool = False
    show_debug_info: bool = False


class AppConfig:
    """
    Main application configuration class.
    
    This class manages all configuration settings and provides
    environment-specific overrides.
    """
    
    def __init__(self, environment: str = "production"):
        """
        Initialize application configuration.
        
        Args:
            environment: Environment name ("development", "production", "testing")
        """
        self.environment = environment
        
        # Initialize configuration sections
        self.cache = CacheConfig()
        self.data = DataConfig()
        self.ui = UIConfig()
        
        # Apply environment-specific overrides
        self._apply_environment_config()
    
    def _apply_environment_config(self):
        """Apply environment-specific configuration overrides."""
        if self.environment == "development":
            # Development settings
            self.cache.cache_ttl_seconds = 300  # 5 minutes for faster development
            self.data.max_retry_attempts = 1  # Faster failure in development
            self.ui.show_debug_info = True
            
        elif self.environment == "testing":
            # Testing settings
            self.cache.enable_data_cache = False  # Disable cache for consistent tests
            self.data.max_retry_attempts = 1
            self.data.retry_delay_seconds = 0.1
            self.ui.show_debug_info = True
            
        elif self.environment == "production":
            # Production settings (defaults are already optimized for production)
            self.cache.enable_data_cache = True
            self.cache.cache_ttl_seconds = 3600  # 1 hour
            self.ui.show_debug_info = False
    
    def get_streamlit_config(self) -> Dict[str, Any]:
        """
        Get Streamlit-specific configuration settings.
        
        Returns:
            Dict[str, Any]: Streamlit configuration dictionary
        """
        return {
            "page_title": "The Cultural Alpha",
            "page_icon": "🎵",
            "layout": "wide",
            "initial_sidebar_state": "expanded"
        }
    
    def get_cache_key(self, event_id: str, analysis_window: int) -> str:
        """
        Generate a cache key for analysis results.
        
        Args:
            event_id: Drop event identifier
            analysis_window: Analysis window in days
            
        Returns:
            str: Cache key
        """
        return f"analysis_{event_id}_{analysis_window}"
    
    def is_cache_enabled(self) -> bool:
        """
        Check if caching is enabled.
        
        Returns:
            bool: True if caching is enabled
        """
        return self.cache.enable_data_cache
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert configuration to dictionary format.
        
        Returns:
            Dict[str, Any]: Configuration as dictionary
        """
        return {
            "environment": self.environment,
            "cache": {
                "enable_data_cache": self.cache.enable_data_cache,
                "cache_ttl_seconds": self.cache.cache_ttl_seconds,
                "max_cache_size": self.cache.max_cache_size,
                "enable_chart_cache": self.cache.enable_chart_cache
            },
            "data": {
                "default_analysis_window": self.data.default_analysis_window,
                "default_fetch_window": self.data.default_fetch_window,
                "max_retry_attempts": self.data.max_retry_attempts,
                "retry_delay_seconds": self.data.retry_delay_seconds,
                "request_timeout_seconds": self.data.request_timeout_seconds
            },
            "ui": {
                "chart_height": self.ui.chart_height,
                "chart_width": self.ui.chart_width,
                "sidebar_width": self.ui.sidebar_width,
                "enable_dark_theme": self.ui.enable_dark_theme,
                "show_debug_info": self.ui.show_debug_info
            }
        }


# Global configuration instance
environment = os.getenv("CULTURAL_ALPHA_ENV", "production")
config = AppConfig(environment=environment)