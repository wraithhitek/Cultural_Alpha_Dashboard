"""
Sidebar UI Component

This module creates the sidebar interface for the Cultural Alpha dashboard,
including the drop event selector and metadata display.
"""

import streamlit as st
from typing import Optional, Dict, Any
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from models.drop_events import DropEventManager, DropEvent
from ui.color_system import ColorSystem


class Sidebar:
    """
    Sidebar component for drop event selection and metadata display.
    
    This class handles the creation and management of the sidebar interface,
    including the dropdown selector and event information display.
    """
    
    def __init__(self):
        """Initialize the Sidebar component."""
        self.drop_event_manager = DropEventManager()
        self.color_system = ColorSystem()
    
    def render(self) -> Optional[DropEvent]:
        """
        Render the complete sidebar interface.
        
        Returns:
            DropEvent or None: Selected drop event or None if no selection
        """
        with st.sidebar:
            # Sidebar header
            st.markdown("# 🎵 The Cultural Alpha")
            st.markdown("*Analyzing the Hype Effect*")
            st.markdown("---")
            
            # Drop event selector
            selected_event = self._render_drop_selector()
            
            if selected_event:
                # Event metadata display
                self._render_event_metadata(selected_event)
                
                # Additional information
                self._render_additional_info()
            else:
                # Default state when no event is selected
                self._render_default_state()
            
            # Footer
            self._render_footer()
            
            return selected_event
    
    def _render_drop_selector(self) -> Optional[DropEvent]:
        """
        Render the drop event selector dropdown.
        
        Returns:
            DropEvent or None: Selected drop event or None if no selection
        """
        st.markdown("### 🎯 Select a Brand-Drop Event")
        
        # Get all events for the dropdown
        all_events = self.drop_event_manager.get_all_events()
        
        if not all_events:
            st.error("No drop events available")
            return None
        
        # Create options for the selectbox
        event_options = ["Select a song..."] + [str(event) for event in all_events]
        
        # Create the selectbox
        selected_option = st.selectbox(
            label="Choose a song that mentions a brand:",
            options=event_options,
            index=0,
            help="Select a famous song that mentions a specific brand to analyze its impact on stock prices"
        )
        
        # Return the selected event
        if selected_option != "Select a song...":
            # Find the event by matching the string representation
            for event in all_events:
                if str(event) == selected_option:
                    return event
        
        return None
    
    def _render_event_metadata(self, event: DropEvent) -> None:
        """
        Render the metadata for the selected drop event.
        
        Args:
            event: The selected drop event
        """
        st.markdown("### 📊 Event Details")
        
        # Create a nice info box with event details
        with st.container():
            # Song information
            st.markdown(f"**🎵 Song:** {event.song_title}")
            st.markdown(f"**🎤 Artist:** {event.artist}")
            st.markdown(f"**📅 Release Date:** {event.release_date.strftime('%B %d, %Y')}")
            
            # Brand and stock information
            st.markdown("---")
            st.markdown(f"**🏢 Brand:** {event.brand_name}")
            st.markdown(f"**📈 Stock Ticker:** `{event.stock_ticker}`")
            
            # Description
            if event.description:
                st.markdown("---")
                st.markdown(f"**📝 Description:**")
                st.markdown(f"*{event.description}*")
    
    def _render_additional_info(self) -> None:
        """Render additional information and controls."""
        st.markdown("---")
        st.markdown("### ⚙️ Analysis Settings")
        
        # Analysis window selector
        analysis_window = st.slider(
            "Analysis Window (days)",
            min_value=3,
            max_value=14,
            value=7,
            help="Number of days before and after release to analyze"
        )
        
        # Store in session state for use by other components
        st.session_state['analysis_window'] = analysis_window
        
        # Show confidence level info
        st.markdown("### 📊 Confidence Levels")
        
        confidence_info = {
            "🟢 High": "Strong data quality, significant price movement",
            "🟡 Medium": "Good data quality, moderate price movement", 
            "🔴 Low": "Limited data or minimal price movement"
        }
        
        for level, description in confidence_info.items():
            st.markdown(f"**{level}:** {description}")
    
    def _render_default_state(self) -> None:
        """Render the default state when no event is selected."""
        st.markdown("### 👋 Welcome!")
        
        st.markdown("""
        Select a **Brand-Drop Event** above to start analyzing the correlation 
        between viral music and stock market performance.
        
        **How it works:**
        1. 🎵 Choose a song that mentions a brand
        2. 📈 We fetch stock data around the release date
        3. 📊 Analyze price movements before vs. after
        4. 🎯 Visualize the "Hype Effect"
        """)
        
        # Show some statistics about available events
        all_events = self.drop_event_manager.get_all_events()
        
        st.markdown("---")
        st.markdown("### 📈 Available Data")
        st.metric("Total Brand-Drop Events", len(all_events))
        
        # Show unique brands and artists
        unique_brands = len(set(event.brand_name for event in all_events))
        unique_artists = len(set(event.artist for event in all_events))
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Unique Brands", unique_brands)
        with col2:
            st.metric("Unique Artists", unique_artists)
    
    def _render_footer(self) -> None:
        """Render the sidebar footer."""
        st.markdown("---")
        st.markdown("""
        <div style='text-align: center; color: #6C757D; font-size: 0.8em;'>
        <p>🎵 Cultural Alpha Dashboard</p>
        <p>Powered by yfinance & Plotly</p>
        </div>
        """, unsafe_allow_html=True)
    
    def get_analysis_settings(self) -> Dict[str, Any]:
        """
        Get current analysis settings from session state.
        
        Returns:
            Dict[str, Any]: Analysis settings
        """
        return {
            'analysis_window': st.session_state.get('analysis_window', 7)
        }
    
    def render_loading_state(self, message: str = "Loading...") -> None:
        """
        Render a loading state in the sidebar.
        
        Args:
            message: Loading message to display
        """
        with st.sidebar:
            st.markdown("---")
            with st.spinner(message):
                st.empty()  # Placeholder for loading animation
    
    def render_error_state(self, error_message: str) -> None:
        """
        Render an error state in the sidebar.
        
        Args:
            error_message: Error message to display
        """
        with st.sidebar:
            st.markdown("---")
            st.error(f"⚠️ {error_message}")
            
            # Provide some helpful suggestions
            st.markdown("**Troubleshooting:**")
            st.markdown("- Check your internet connection")
            st.markdown("- Try selecting a different event")
            st.markdown("- Refresh the page if issues persist")
    
    def render_success_state(self, correlation_result) -> None:
        """
        Render a success state with quick metrics in the sidebar.
        
        Args:
            correlation_result: The correlation analysis result
        """
        if not correlation_result:
            return
            
        with st.sidebar:
            st.markdown("---")
            st.markdown("### 🎯 Quick Results")
            
            # Color-coded metric
            color = self.color_system.get_correlation_color(correlation_result)
            
            # Use Streamlit's metric component with color
            delta_color = "normal" if correlation_result.trend_direction == "up" else "inverse"
            
            st.metric(
                label="Hype Effect",
                value=correlation_result.format_percentage(),
                delta=correlation_result.trend_direction.upper(),
                delta_color=delta_color
            )
            
            # Confidence indicator
            confidence_color = self.color_system.get_confidence_color(correlation_result.confidence_level)
            
            st.markdown(f"""
            <div style='padding: 0.5rem; border-left: 4px solid {confidence_color}; background-color: rgba(108, 117, 125, 0.1);'>
                <strong>Confidence:</strong> {correlation_result.confidence_level.title()}
            </div>
            """, unsafe_allow_html=True)