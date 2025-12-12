"""
Trend-Based Color System

This module provides consistent coloring across the Cultural Alpha dashboard
based on stock price trends and correlation results.
"""

from typing import Dict, Any, Optional
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from models.data_models import CorrelationResult


class ColorSystem:
    """
    Centralized color management for consistent trend-based coloring.
    
    This class ensures that all UI components use the same color scheme
    for representing positive and negative stock price movements.
    """
    
    # Primary trend colors
    GREEN_PRIMARY = "#00C851"      # Success green for positive trends
    RED_PRIMARY = "#FF4444"        # Error red for negative trends
    
    # Secondary trend colors (lighter variants)
    GREEN_SECONDARY = "#A8E6CF"    # Light green for backgrounds
    RED_SECONDARY = "#FFB3B3"      # Light red for backgrounds
    
    # Neutral colors
    GRAY_PRIMARY = "#6C757D"       # Muted gray for annotations
    GRAY_SECONDARY = "#E9ECEF"     # Light gray for grids
    BLUE_PRIMARY = "#007BFF"       # Default blue for neutral states
    
    # Background colors
    WHITE = "#FFFFFF"
    LIGHT_GRAY = "#F8F9FA"
    
    # Confidence level colors
    CONFIDENCE_HIGH = "#28A745"    # Dark green for high confidence
    CONFIDENCE_MEDIUM = "#FFC107"  # Yellow for medium confidence
    CONFIDENCE_LOW = "#DC3545"     # Red for low confidence
    
    @classmethod
    def get_trend_color(cls, trend_direction: str, intensity: str = "primary") -> str:
        """
        Get color based on trend direction.
        
        Args:
            trend_direction: "up" or "down"
            intensity: "primary" or "secondary" for color intensity
            
        Returns:
            str: Hex color code
        """
        if trend_direction == "up":
            return cls.GREEN_PRIMARY if intensity == "primary" else cls.GREEN_SECONDARY
        elif trend_direction == "down":
            return cls.RED_PRIMARY if intensity == "primary" else cls.RED_SECONDARY
        else:
            return cls.BLUE_PRIMARY
    
    @classmethod
    def get_correlation_color(cls, correlation_result: CorrelationResult, intensity: str = "primary") -> str:
        """
        Get color based on correlation result.
        
        Args:
            correlation_result: The correlation analysis result
            intensity: "primary" or "secondary" for color intensity
            
        Returns:
            str: Hex color code
        """
        return cls.get_trend_color(correlation_result.trend_direction, intensity)
    
    @classmethod
    def get_percentage_color(cls, percentage_change: float, intensity: str = "primary") -> str:
        """
        Get color based on percentage change value.
        
        Args:
            percentage_change: The percentage change value
            intensity: "primary" or "secondary" for color intensity
            
        Returns:
            str: Hex color code
        """
        trend_direction = "up" if percentage_change > 0 else "down"
        return cls.get_trend_color(trend_direction, intensity)
    
    @classmethod
    def get_confidence_color(cls, confidence_level: str) -> str:
        """
        Get color based on confidence level.
        
        Args:
            confidence_level: "high", "medium", or "low"
            
        Returns:
            str: Hex color code
        """
        confidence_colors = {
            "high": cls.CONFIDENCE_HIGH,
            "medium": cls.CONFIDENCE_MEDIUM,
            "low": cls.CONFIDENCE_LOW
        }
        return confidence_colors.get(confidence_level.lower(), cls.GRAY_PRIMARY)
    
    @classmethod
    def get_chart_colors(cls, correlation_result: Optional[CorrelationResult] = None) -> Dict[str, str]:
        """
        Get a complete color scheme for chart styling.
        
        Args:
            correlation_result: Optional correlation result for trend-based coloring
            
        Returns:
            Dict[str, str]: Dictionary of color assignments
        """
        if correlation_result:
            primary_color = cls.get_correlation_color(correlation_result, "primary")
            secondary_color = cls.get_correlation_color(correlation_result, "secondary")
        else:
            primary_color = cls.BLUE_PRIMARY
            secondary_color = cls.GRAY_SECONDARY
        
        return {
            "line_color": primary_color,
            "marker_color": primary_color,
            "fill_color": secondary_color,
            "background_color": cls.WHITE,
            "grid_color": cls.GRAY_SECONDARY,
            "annotation_color": cls.GRAY_PRIMARY,
            "text_color": "#212529"  # Dark text for readability
        }
    
    @classmethod
    def get_streamlit_colors(cls, correlation_result: Optional[CorrelationResult] = None) -> Dict[str, str]:
        """
        Get colors formatted for Streamlit components.
        
        Args:
            correlation_result: Optional correlation result for trend-based coloring
            
        Returns:
            Dict[str, str]: Dictionary of Streamlit-compatible colors
        """
        colors = cls.get_chart_colors(correlation_result)
        
        # Convert to Streamlit format (some components expect different formats)
        return {
            "primary": colors["line_color"],
            "secondary": colors["fill_color"],
            "success": cls.GREEN_PRIMARY,
            "warning": cls.CONFIDENCE_MEDIUM,
            "error": cls.RED_PRIMARY,
            "info": cls.BLUE_PRIMARY
        }
    
    @classmethod
    def apply_trend_styling(cls, element_type: str, trend_direction: str) -> Dict[str, Any]:
        """
        Get complete styling dictionary for UI elements based on trend.
        
        Args:
            element_type: "metric", "chart", "button", etc.
            trend_direction: "up" or "down"
            
        Returns:
            Dict[str, Any]: Styling properties
        """
        primary_color = cls.get_trend_color(trend_direction, "primary")
        secondary_color = cls.get_trend_color(trend_direction, "secondary")
        
        if element_type == "metric":
            return {
                "color": primary_color,
                "background_color": secondary_color,
                "border_color": primary_color,
                "text_color": primary_color
            }
        elif element_type == "chart":
            return {
                "line_color": primary_color,
                "marker_color": primary_color,
                "fill_color": secondary_color,
                "hover_color": primary_color
            }
        elif element_type == "button":
            return {
                "background_color": primary_color,
                "text_color": cls.WHITE,
                "border_color": primary_color,
                "hover_background": secondary_color,
                "hover_text": primary_color
            }
        else:
            return {
                "color": primary_color,
                "background_color": secondary_color
            }
    
    @classmethod
    def get_css_variables(cls) -> str:
        """
        Generate CSS custom properties for consistent styling.
        
        Returns:
            str: CSS variables definition
        """
        return f"""
        :root {{
            --color-green-primary: {cls.GREEN_PRIMARY};
            --color-green-secondary: {cls.GREEN_SECONDARY};
            --color-red-primary: {cls.RED_PRIMARY};
            --color-red-secondary: {cls.RED_SECONDARY};
            --color-blue-primary: {cls.BLUE_PRIMARY};
            --color-gray-primary: {cls.GRAY_PRIMARY};
            --color-gray-secondary: {cls.GRAY_SECONDARY};
            --color-white: {cls.WHITE};
            --color-confidence-high: {cls.CONFIDENCE_HIGH};
            --color-confidence-medium: {cls.CONFIDENCE_MEDIUM};
            --color-confidence-low: {cls.CONFIDENCE_LOW};
        }}
        """