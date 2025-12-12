"""
Main Panel UI Component

This module creates the main content area for the Cultural Alpha dashboard,
including chart display, correlation metrics, and loading states.
"""

import streamlit as st
import plotly.graph_objects as go
from typing import Optional, Dict, Any
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from models.data_models import DropEvent, CorrelationResult
from ui.color_system import ColorSystem


class MainPanel:
    """
    Main panel component for chart visualization and metrics display.
    
    This class handles the creation and management of the main content area,
    including interactive charts, correlation metrics, and status feedback.
    """
    
    def __init__(self):
        """Initialize the Main Panel component."""
        self.color_system = ColorSystem()
    
    def render_welcome_screen(self) -> None:
        """Render the welcome screen when no event is selected."""
        st.markdown("""
        ## Welcome to The Cultural Alpha! 🎵📈
        
        This dashboard analyzes the **"Hype Effect"** - the correlation between viral music 
        releases mentioning specific brands and subsequent stock price movements.
        
        ### How to Use:
        1. **Select a Brand-Drop Event** from the sidebar
        2. **View the interactive chart** showing stock price movements
        3. **Analyze the correlation** between song release and stock performance
        4. **Explore the data** with different time windows and confidence levels
        
        ### Featured Analysis:
        - 🎵 **19 curated brand-drop events** from popular songs
        - 📈 **Real-time stock data** via Yahoo Finance
        - 📊 **Interactive visualizations** with Plotly
        - 🎯 **Correlation metrics** with confidence levels
        
        **Get started by selecting a song from the sidebar!** 👈
        """)
        
        # Add some example events as preview
        st.markdown("### 🎵 Featured Brand-Drop Events")
        
        examples = [
            ("🎤 Sicko Mode", "Travis Scott → Nike (NKE)", "August 2018"),
            ("🎤 Tom Ford", "Jay-Z → Estee Lauder (EL)", "July 2013"),
            ("🎤 Versace", "Migos → Capri Holdings (CPRI)", "July 2013"),
            ("🎤 Gucci Gang", "Lil Pump → Kering (KER.PA)", "August 2017")
        ]
        
        for song, brand, date in examples:
            st.markdown(f"**{song}** - {brand} - *{date}*")
    
    def render_analysis_view(
        self, 
        drop_event: DropEvent,
        chart_figure: Optional[go.Figure] = None,
        correlation_result: Optional[CorrelationResult] = None,
        detailed_analysis: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Render the main analysis view with chart and metrics.
        
        Args:
            drop_event: The selected drop event
            chart_figure: Optional Plotly figure for the chart
            correlation_result: Optional correlation analysis result
            detailed_analysis: Optional detailed analysis data
        """
        # Event header
        self._render_event_header(drop_event)
        
        # Main metrics row
        if correlation_result:
            self._render_correlation_metrics(correlation_result)
        
        # Chart section
        if chart_figure:
            self._render_chart_section(chart_figure, drop_event)
        else:
            self._render_chart_placeholder()
        
        # Detailed analysis section
        if detailed_analysis:
            self._render_detailed_analysis(detailed_analysis)
    
    def _render_event_header(self, drop_event: DropEvent) -> None:
        """
        Render the header section with event information.
        
        Args:
            drop_event: The selected drop event
        """
        # Main title with event info
        st.markdown(f"""
        ## 🎵 {drop_event.song_title} by {drop_event.artist}
        ### 📈 Impact on {drop_event.brand_name} ({drop_event.stock_ticker})
        """)
        
        # Event details in columns
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                label="🎵 Song",
                value=drop_event.song_title
            )
        
        with col2:
            st.metric(
                label="🎤 Artist", 
                value=drop_event.artist
            )
        
        with col3:
            st.metric(
                label="🏢 Brand",
                value=drop_event.brand_name
            )
        
        with col4:
            st.metric(
                label="📈 Ticker",
                value=drop_event.stock_ticker
            )
        
        # Release date and description
        st.markdown(f"**📅 Release Date:** {drop_event.release_date.strftime('%B %d, %Y')}")
        
        if drop_event.description:
            st.markdown(f"*{drop_event.description}*")
        
        st.markdown("---")
    
    def _render_correlation_metrics(self, correlation_result: CorrelationResult) -> None:
        """
        Render the correlation metrics section.
        
        Args:
            correlation_result: The correlation analysis result
        """
        st.markdown("### 🎯 Hype Effect Analysis")
        
        # Main metrics in columns
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            # Main correlation score with color coding
            delta_color = "normal" if correlation_result.trend_direction == "up" else "inverse"
            
            st.metric(
                label="📊 Price Change",
                value=correlation_result.format_percentage(),
                delta=correlation_result.trend_direction.upper(),
                delta_color=delta_color,
                help="Percentage change in stock price 7 days after vs 7 days before release"
            )
        
        with col2:
            st.metric(
                label="📈 Before Release",
                value=f"${correlation_result.before_period_avg:.2f}",
                help="Average stock price in the 7 days before release"
            )
        
        with col3:
            st.metric(
                label="📈 After Release", 
                value=f"${correlation_result.after_period_avg:.2f}",
                help="Average stock price in the 7 days after release"
            )
        
        with col4:
            # Confidence level with color coding
            confidence_color = self.color_system.get_confidence_color(correlation_result.confidence_level)
            
            st.markdown(f"""
            <div style='text-align: center;'>
                <div style='font-size: 0.875rem; color: #6c757d; margin-bottom: 0.25rem;'>🎯 Confidence</div>
                <div style='font-size: 1.875rem; font-weight: 600; color: {confidence_color};'>
                    {correlation_result.confidence_level.title()}
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        # Interpretation
        self._render_interpretation(correlation_result)
    
    def _render_interpretation(self, correlation_result: CorrelationResult) -> None:
        """
        Render interpretation of the correlation results.
        
        Args:
            correlation_result: The correlation analysis result
        """
        # Determine interpretation based on results
        change_magnitude = abs(correlation_result.percentage_change)
        trend = correlation_result.trend_direction
        confidence = correlation_result.confidence_level
        
        # Create interpretation message
        if change_magnitude > 5:
            magnitude_desc = "significant"
        elif change_magnitude > 2:
            magnitude_desc = "moderate"
        else:
            magnitude_desc = "minimal"
        
        trend_desc = "increased" if trend == "up" else "decreased"
        
        interpretation = f"""
        **📝 Interpretation:** The stock price {trend_desc} by {correlation_result.format_percentage()} 
        in the week following the song release, showing a **{magnitude_desc}** hype effect 
        with **{confidence}** confidence based on data quality and price movement patterns.
        """
        
        # Color code the interpretation box
        box_color = self.color_system.get_correlation_color(correlation_result, "secondary")
        border_color = self.color_system.get_correlation_color(correlation_result, "primary")
        
        st.markdown(f"""
        <div style='padding: 1rem; border-left: 4px solid {border_color}; background-color: {box_color}; border-radius: 0.25rem; margin: 1rem 0;'>
            {interpretation}
        </div>
        """, unsafe_allow_html=True)
    
    def _render_chart_section(self, chart_figure: go.Figure, drop_event: DropEvent) -> None:
        """
        Render the chart section with the Plotly figure.
        
        Args:
            chart_figure: The Plotly figure to display
            drop_event: The drop event for context
        """
        st.markdown("### 📊 Stock Price Movement")
        
        # Chart description
        st.markdown(f"""
        Interactive chart showing **{drop_event.brand_name} ({drop_event.stock_ticker})** 
        stock price movements around the release of **"{drop_event.song_title}"**. 
        The vertical dotted line marks the song release date.
        """)
        
        # Display the chart
        st.plotly_chart(chart_figure, use_container_width=True)
        
        # Chart controls and info
        with st.expander("📋 Chart Information"):
            st.markdown("""
            **Chart Features:**
            - 🎵 **Release Date Annotation**: Vertical dotted line marks the song release
            - 🎨 **Trend Coloring**: Green for price increases, red for decreases
            - 🖱️ **Interactive**: Hover for detailed price information
            - 📅 **Time Window**: 30 days before and after release date
            
            **How to Read:**
            - Look for price movements around the release date
            - Compare the trend before vs. after the vertical line
            - Consider the overall market context and volatility
            """)
    
    def _render_chart_placeholder(self) -> None:
        """Render a placeholder when no chart is available."""
        st.markdown("### 📊 Stock Price Movement")
        
        with st.container():
            st.info("📈 Loading stock data and generating chart...")
            
            # Placeholder chart area
            placeholder_chart = go.Figure()
            placeholder_chart.add_annotation(
                text="Chart will appear here",
                xref="paper", yref="paper",
                x=0.5, y=0.5,
                showarrow=False,
                font=dict(size=20, color="gray")
            )
            placeholder_chart.update_layout(
                height=400,
                showlegend=False,
                xaxis=dict(visible=False),
                yaxis=dict(visible=False)
            )
            
            st.plotly_chart(placeholder_chart, use_container_width=True)
    
    def _render_detailed_analysis(self, detailed_analysis: Dict[str, Any]) -> None:
        """
        Render detailed analysis section with additional metrics.
        
        Args:
            detailed_analysis: Detailed analysis data
        """
        with st.expander("📈 Detailed Analysis", expanded=False):
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("#### Before Release Period")
                before_data = detailed_analysis['before_period']
                
                st.metric("Average Price", f"${before_data['avg_price']:.2f}")
                st.metric("Price Range", f"${before_data['min_price']:.2f} - ${before_data['max_price']:.2f}")
                st.metric("Volatility", f"{before_data['volatility']:.2f}%")
                st.metric("Data Points", before_data['data_points'])
            
            with col2:
                st.markdown("#### After Release Period")
                after_data = detailed_analysis['after_period']
                
                st.metric("Average Price", f"${after_data['avg_price']:.2f}")
                st.metric("Price Range", f"${after_data['min_price']:.2f} - ${after_data['max_price']:.2f}")
                st.metric("Volatility", f"{after_data['volatility']:.2f}%")
                st.metric("Data Points", after_data['data_points'])
            
            # Analysis metadata
            st.markdown("#### Analysis Metadata")
            metadata = detailed_analysis['analysis_metadata']
            
            col3, col4 = st.columns(2)
            with col3:
                st.metric("Analysis Window", f"{metadata['analysis_window_days']} days")
                st.metric("Total Data Points", metadata['total_data_points'])
            
            with col4:
                st.metric("Release Date", metadata['release_date'].strftime('%Y-%m-%d'))
                st.metric("Confidence Level", metadata['confidence_level'].title())
    
    def render_loading_state(self, message: str = "Analyzing data...") -> None:
        """
        Render a loading state in the main panel.
        
        Args:
            message: Loading message to display
        """
        st.markdown("### 🔄 Processing...")
        
        with st.spinner(message):
            # Progress indicators
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            # Simulate progress steps
            import time
            steps = [
                "Fetching stock data...",
                "Calculating correlations...", 
                "Generating visualizations...",
                "Finalizing analysis..."
            ]
            
            for i, step in enumerate(steps):
                status_text.text(step)
                progress_bar.progress((i + 1) / len(steps))
                time.sleep(0.5)  # Simulate processing time
            
            status_text.text("Complete!")
    
    def render_error_state(self, error_message: str, drop_event: Optional[DropEvent] = None) -> None:
        """
        Render an error state in the main panel.
        
        Args:
            error_message: Error message to display
            drop_event: Optional drop event for context
        """
        if drop_event:
            st.markdown(f"## ⚠️ Analysis Error - {drop_event.song_title}")
        else:
            st.markdown("## ⚠️ Analysis Error")
        
        st.error(f"**Error:** {error_message}")
        
        # Troubleshooting suggestions
        st.markdown("### 🔧 Troubleshooting")
        
        suggestions = [
            "**Check Internet Connection**: Ensure you have a stable internet connection for stock data fetching",
            "**Try Different Event**: Some stocks may have limited data availability",
            "**Refresh Page**: Sometimes a simple refresh resolves temporary issues",
            "**Check Date Range**: Very old events may have limited historical data"
        ]
        
        for suggestion in suggestions:
            st.markdown(f"- {suggestion}")
        
        # Retry button
        if st.button("🔄 Retry Analysis"):
            st.experimental_rerun()