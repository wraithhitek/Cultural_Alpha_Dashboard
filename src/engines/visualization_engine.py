"""
Visualization Engine - Chart Generation Component

This module handles the creation of interactive Plotly charts for visualizing
stock price movements around song release dates.
"""

import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import logging
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from models.data_models import DropEvent, CorrelationResult
from ui.color_system import ColorSystem


class VisualizationEngine:
    """
    Engine for creating interactive visualizations of stock price correlations.
    
    This class generates Plotly charts that show stock price movements with
    clear annotations for song release dates and trend-based coloring.
    """
    
    def __init__(self):
        """Initialize the Visualization Engine."""
        self.logger = logging.getLogger(__name__)
        
        # Chart styling constants
        self.CHART_HEIGHT = 500
        self.CHART_WIDTH = None  # Auto-width
        self.color_system = ColorSystem()
    
    def create_ripple_chart(
        self, 
        stock_data: pd.DataFrame, 
        release_date: datetime,
        drop_event: Optional[DropEvent] = None,
        correlation_result: Optional[CorrelationResult] = None
    ) -> Optional[go.Figure]:
        """
        Create an interactive line chart showing stock price movements around release date.
        
        Args:
            stock_data: DataFrame with Date and Adj Close columns
            release_date: The song release date for annotation
            drop_event: Optional drop event information for title
            correlation_result: Optional correlation result for coloring
            
        Returns:
            plotly.Figure or None: Interactive chart or None if creation failed
        """
        if stock_data is None or stock_data.empty:
            self.logger.error("No stock data provided for chart creation")
            return None
        
        try:
            # Prepare data
            data = stock_data.copy()
            
            # Ensure Date column is datetime
            if not pd.api.types.is_datetime64_any_dtype(data['Date']):
                data['Date'] = pd.to_datetime(data['Date'])
            
            # Remove timezone info for consistent handling
            data['Date'] = data['Date'].dt.tz_localize(None)
            release_date_naive = release_date.replace(tzinfo=None) if release_date.tzinfo else release_date
            
            # Sort by date
            data = data.sort_values('Date').reset_index(drop=True)
            
            # Determine line color based on correlation result
            line_color = self._get_trend_color(correlation_result)
            
            # Create the main line chart
            fig = go.Figure()
            
            # Add the stock price line
            fig.add_trace(go.Scatter(
                x=data['Date'],
                y=data['Adj Close'],
                mode='lines+markers',
                name='Stock Price',
                line=dict(
                    color=line_color,
                    width=3
                ),
                marker=dict(
                    size=6,
                    color=line_color,
                    line=dict(width=1, color='white')
                ),
                hovertemplate='<b>%{fullData.name}</b><br>' +
                             'Date: %{x|%Y-%m-%d}<br>' +
                             'Price: $%{y:.2f}<br>' +
                             '<extra></extra>',
                hoverlabel=dict(
                    bgcolor=line_color,
                    font_color='white'
                )
            ))
            
            # Add release date annotation
            fig = self.add_release_annotation(fig, release_date_naive, drop_event)
            
            # Update layout
            fig = self._update_chart_layout(fig, drop_event, correlation_result)
            
            self.logger.info("Ripple chart created successfully")
            return fig
            
        except Exception as e:
            self.logger.error(f"Chart creation failed: {str(e)}")
            return None
    
    def add_release_annotation(
        self, 
        fig: go.Figure, 
        release_date: datetime,
        drop_event: Optional[DropEvent] = None
    ) -> go.Figure:
        """
        Add a prominent vertical dotted line annotation at the song release date.
        
        Args:
            fig: The Plotly figure to annotate
            release_date: The song release date
            drop_event: Optional drop event for annotation text
            
        Returns:
            go.Figure: The annotated figure
        """
        try:
            # Add vertical line at release date
            fig.add_vline(
                x=release_date,
                line_dash="dot",
                line_color=self.color_system.GRAY_PRIMARY,
                line_width=3,
                annotation_text="🎵 Song Release",
                annotation_position="top",
                annotation=dict(
                    font=dict(size=12, color=self.color_system.GRAY_PRIMARY),
                    bgcolor="rgba(255,255,255,0.8)",
                    bordercolor=self.color_system.GRAY_PRIMARY,
                    borderwidth=1
                )
            )
            
            # Add additional annotation with song details if available
            if drop_event:
                annotation_text = f"{drop_event.song_title}<br>by {drop_event.artist}"
                
                fig.add_annotation(
                    x=release_date,
                    y=0.95,  # Position near top of chart
                    yref="paper",
                    text=annotation_text,
                    showarrow=True,
                    arrowhead=2,
                    arrowsize=1,
                    arrowwidth=2,
                    arrowcolor=self.color_system.GRAY_PRIMARY,
                    ax=0,
                    ay=-30,
                    bgcolor="rgba(255,255,255,0.9)",
                    bordercolor=self.color_system.GRAY_PRIMARY,
                    borderwidth=1,
                    font=dict(size=10, color=self.color_system.GRAY_PRIMARY)
                )
            
            return fig
            
        except Exception as e:
            self.logger.error(f"Annotation addition failed: {str(e)}")
            return fig
    
    def apply_trend_coloring(
        self, 
        fig: go.Figure, 
        trend_direction: str
    ) -> go.Figure:
        """
        Apply consistent trend-based coloring to the chart.
        
        Args:
            fig: The Plotly figure to color
            trend_direction: "up" for green, "down" for red
            
        Returns:
            go.Figure: The colored figure
        """
        try:
            color = self.color_system.get_trend_color(trend_direction, "primary")
            
            # Update the line color
            if fig.data:
                fig.data[0].line.color = color
                fig.data[0].marker.color = color
                fig.data[0].hoverlabel.bgcolor = color
            
            return fig
            
        except Exception as e:
            self.logger.error(f"Trend coloring failed: {str(e)}")
            return fig
    
    def create_correlation_metric_chart(
        self, 
        correlation_result: CorrelationResult
    ) -> Optional[go.Figure]:
        """
        Create a visual representation of the correlation metric.
        
        Args:
            correlation_result: The correlation analysis result
            
        Returns:
            go.Figure or None: Metric visualization or None if creation failed
        """
        try:
            # Create a simple gauge chart for the correlation score
            fig = go.Figure(go.Indicator(
                mode="gauge+number+delta",
                value=correlation_result.percentage_change,
                domain={'x': [0, 1], 'y': [0, 1]},
                title={'text': "Hype Effect Score"},
                delta={'reference': 0, 'suffix': "%"},
                gauge={
                    'axis': {'range': [-20, 20]},
                    'bar': {'color': correlation_result.get_color()},
                    'steps': [
                        {'range': [-20, -5], 'color': "lightcoral"},
                        {'range': [-5, 5], 'color': "lightgray"},
                        {'range': [5, 20], 'color': "lightgreen"}
                    ],
                    'threshold': {
                        'line': {'color': "red", 'width': 4},
                        'thickness': 0.75,
                        'value': 0
                    }
                }
            ))
            
            fig.update_layout(
                height=300,
                font={'color': "darkblue", 'family': "Arial"}
            )
            
            return fig
            
        except Exception as e:
            self.logger.error(f"Correlation metric chart creation failed: {str(e)}")
            return None
    
    def _get_trend_color(self, correlation_result: Optional[CorrelationResult]) -> str:
        """
        Get the appropriate color based on correlation result.
        
        Args:
            correlation_result: Optional correlation result
            
        Returns:
            str: Color code for the trend
        """
        if correlation_result is None:
            return self.color_system.BLUE_PRIMARY
        
        return self.color_system.get_correlation_color(correlation_result, "primary")
    
    def _update_chart_layout(
        self, 
        fig: go.Figure, 
        drop_event: Optional[DropEvent] = None,
        correlation_result: Optional[CorrelationResult] = None
    ) -> go.Figure:
        """
        Update the chart layout with proper styling and titles.
        
        Args:
            fig: The Plotly figure to update
            drop_event: Optional drop event for title
            correlation_result: Optional correlation result for subtitle
            
        Returns:
            go.Figure: The updated figure
        """
        try:
            # Create title
            title_text = "Stock Price Movement"
            if drop_event:
                title_text = f"{drop_event.brand_name} ({drop_event.stock_ticker}) - {drop_event.song_title}"
            
            # Create subtitle with correlation info
            subtitle_text = ""
            if correlation_result:
                subtitle_text = f"Hype Effect: {correlation_result.format_percentage()} ({correlation_result.confidence_level} confidence)"
            
            # Update layout
            fig.update_layout(
                title=dict(
                    text=f"<b>{title_text}</b><br><sub>{subtitle_text}</sub>",
                    x=0.5,
                    font=dict(size=16)
                ),
                xaxis=dict(
                    title="Date",
                    showgrid=True,
                    gridcolor=self.color_system.GRAY_SECONDARY,
                    gridwidth=1
                ),
                yaxis=dict(
                    title="Stock Price ($)",
                    showgrid=True,
                    gridcolor=self.color_system.GRAY_SECONDARY,
                    gridwidth=1,
                    tickformat="$.2f"
                ),
                plot_bgcolor=self.color_system.WHITE,
                paper_bgcolor=self.color_system.WHITE,
                height=self.CHART_HEIGHT,
                width=self.CHART_WIDTH,
                hovermode='x unified',
                showlegend=False,
                margin=dict(l=50, r=50, t=80, b=50)
            )
            
            return fig
            
        except Exception as e:
            self.logger.error(f"Layout update failed: {str(e)}")
            return fig
    
    def create_comparison_chart(
        self, 
        multiple_results: Dict[str, Dict[str, Any]]
    ) -> Optional[go.Figure]:
        """
        Create a comparison chart showing multiple drop events.
        
        Args:
            multiple_results: Dictionary of event_id -> {stock_data, correlation_result, drop_event}
            
        Returns:
            go.Figure or None: Comparison chart or None if creation failed
        """
        try:
            fig = go.Figure()
            
            for event_id, result_data in multiple_results.items():
                correlation_result = result_data.get('correlation_result')
                drop_event = result_data.get('drop_event')
                
                if correlation_result and drop_event:
                    # Add bar for this event
                    color = self.color_system.get_correlation_color(correlation_result, "primary")
                    
                    fig.add_trace(go.Bar(
                        x=[f"{drop_event.song_title}<br>({drop_event.stock_ticker})"],
                        y=[correlation_result.percentage_change],
                        name=drop_event.song_title,
                        marker_color=color,
                        hovertemplate=f'<b>{drop_event.song_title}</b><br>' +
                                     f'Artist: {drop_event.artist}<br>' +
                                     f'Brand: {drop_event.brand_name}<br>' +
                                     f'Change: {correlation_result.format_percentage()}<br>' +
                                     f'Confidence: {correlation_result.confidence_level}<br>' +
                                     '<extra></extra>'
                    ))
            
            # Update layout for comparison chart
            fig.update_layout(
                title="<b>Hype Effect Comparison</b><br><sub>Stock Price Changes After Song Releases</sub>",
                xaxis_title="Songs & Brands",
                yaxis_title="Price Change (%)",
                showlegend=False,
                height=400,
                plot_bgcolor=self.color_system.WHITE,
                paper_bgcolor=self.color_system.WHITE
            )
            
            # Add horizontal line at 0%
            fig.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.5)
            
            return fig
            
        except Exception as e:
            self.logger.error(f"Comparison chart creation failed: {str(e)}")
            return None