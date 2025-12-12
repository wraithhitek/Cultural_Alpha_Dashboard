"""
Cultural Alpha Dashboard - Main Application Entry Point

A Streamlit application that visualizes the "Hype Effect" of viral music 
on stock market performance by analyzing brand mentions in popular songs.
"""

import streamlit as st
import sys
import logging
from datetime import datetime

# Add src to path for imports
sys.path.append('src')

# Import all components
from ui.sidebar import Sidebar
from ui.main_panel import MainPanel
from ui.error_handler import error_handler, loading_manager, FeedbackType
from engines.market_weaver import MarketWeaverEngine
from engines.analysis_engine import AnalysisEngine
from engines.visualization_engine import VisualizationEngine
from models.drop_events import DropEventManager
from config.app_config import config
from utils.cache_manager import cache_manager


class CulturalAlphaDashboard:
    """
    Main dashboard application class that orchestrates all components.
    
    This class manages the integration between UI components, data engines,
    and handles the complete user workflow from event selection to analysis.
    """
    
    def __init__(self):
        """Initialize the dashboard with all components."""
        # UI Components
        self.sidebar = Sidebar()
        self.main_panel = MainPanel()
        
        # Data Engines
        self.market_engine = MarketWeaverEngine()
        self.analysis_engine = AnalysisEngine()
        self.viz_engine = VisualizationEngine()
        
        # Data Manager
        self.drop_manager = DropEventManager()
        
        # Configure logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
    
    def run(self):
        """Main application entry point."""
        # Configure Streamlit page with config settings
        streamlit_config = config.get_streamlit_config()
        st.set_page_config(**streamlit_config)
        
        # Initialize session state
        self._initialize_session_state()
        
        # Show debug info if enabled
        if config.ui.show_debug_info:
            self._show_debug_panel()
        
        # Main title
        st.title("🎵 The Cultural Alpha Dashboard")
        st.markdown("*Visualizing the Hype Effect of Viral Music on Stock Markets*")
        
        # Render sidebar and get selected event
        selected_event = self.sidebar.render()
        
        # Main content area
        if selected_event:
            self._handle_event_analysis(selected_event)
        else:
            # Render welcome screen
            self.main_panel.render_welcome_screen()
    
    def _initialize_session_state(self):
        """Initialize Streamlit session state variables."""
        if 'current_event_id' not in st.session_state:
            st.session_state.current_event_id = None
        
        if 'analysis_window' not in st.session_state:
            st.session_state.analysis_window = config.data.default_analysis_window
        
        if 'app_initialized' not in st.session_state:
            st.session_state.app_initialized = True
            self.logger.info(f"Application initialized in {config.environment} mode")
    
    def _handle_event_analysis(self, selected_event):
        """
        Handle the complete analysis workflow for a selected event.
        
        Args:
            selected_event: The selected drop event to analyze
        """
        # Check if we need to run analysis (event changed or not cached)
        event_changed = st.session_state.current_event_id != selected_event.id
        analysis_window = st.session_state.get('analysis_window', config.data.default_analysis_window)
        
        # Try to get cached results first
        cached_results = cache_manager.get_cached_analysis_result(selected_event.id, analysis_window)
        
        if event_changed or cached_results is None:
            # Update current event
            st.session_state.current_event_id = selected_event.id
            
            # Run the analysis workflow
            self._run_analysis_workflow(selected_event)
        else:
            # Use cached results
            self._display_cached_results(selected_event, cached_results)
    
    def _run_analysis_workflow(self, selected_event):
        """
        Run the complete analysis workflow with proper error handling and feedback.
        
        Args:
            selected_event: The drop event to analyze
        """
        try:
            # Show loading state
            with st.spinner("🔄 Analyzing the Hype Effect..."):
                # Step 1: Fetch stock data (check cache first)
                progress_bar, status_text = loading_manager.create_progress_tracker(4, "Analysis Progress")
                
                # Update progress: Fetching data
                loading_manager.update_progress(progress_bar, status_text, 0, 4, "Fetching stock data...")
                
                # Try cache first
                stock_data = cache_manager.get_cached_stock_data(
                    selected_event.stock_ticker,
                    selected_event.release_date,
                    config.data.default_fetch_window
                )
                
                if stock_data is None:
                    # Fetch from API
                    stock_data = error_handler.with_error_handling(
                        lambda: self.market_engine.fetch_stock_data(
                            selected_event.stock_ticker,
                            selected_event.release_date,
                            window_days=config.data.default_fetch_window
                        ),
                        f"Fetching stock data for {selected_event.stock_ticker}"
                    )
                    
                    # Cache the fetched data
                    if stock_data is not None:
                        cache_manager.cache_stock_data(
                            selected_event.stock_ticker,
                            selected_event.release_date,
                            config.data.default_fetch_window,
                            stock_data
                        )
                
                if stock_data is None:
                    self._handle_analysis_failure(selected_event, "Failed to fetch stock data")
                    return
                
                # Update progress: Calculating correlation
                loading_manager.update_progress(progress_bar, status_text, 1, 4, "Calculating correlation...")
                
                analysis_window = st.session_state.get('analysis_window', 7)
                correlation_result = error_handler.with_error_handling(
                    lambda: self.analysis_engine.calculate_correlation_score(
                        stock_data,
                        selected_event.release_date,
                        analysis_window_days=analysis_window
                    ),
                    "Calculating correlation score"
                )
                
                if correlation_result is None:
                    self._handle_analysis_failure(selected_event, "Failed to calculate correlation")
                    return
                
                # Update progress: Creating visualization
                loading_manager.update_progress(progress_bar, status_text, 2, 4, "Creating visualization...")
                
                chart_figure = error_handler.with_error_handling(
                    lambda: self.viz_engine.create_ripple_chart(
                        stock_data,
                        selected_event.release_date,
                        selected_event,
                        correlation_result
                    ),
                    "Creating chart visualization"
                )
                
                # Update progress: Generating detailed analysis
                loading_manager.update_progress(progress_bar, status_text, 3, 4, "Finalizing analysis...")
                
                detailed_analysis = error_handler.with_error_handling(
                    lambda: self.analysis_engine.get_detailed_analysis(
                        stock_data,
                        selected_event.release_date,
                        analysis_window_days=analysis_window
                    ),
                    "Generating detailed analysis"
                )
                
                # Complete progress
                progress_bar.progress(1.0)
                status_text.text("Analysis complete!")
                
                # Cache the results
                cache_manager.cache_analysis_result(
                    selected_event.id,
                    analysis_window,
                    correlation_result,
                    detailed_analysis
                )
                
                if chart_figure:
                    cache_manager.cache_chart_figure(
                        selected_event.id,
                        analysis_window,
                        chart_figure
                    )
                
                analysis_results = {
                    'stock_data': stock_data,
                    'correlation_result': correlation_result,
                    'chart_figure': chart_figure,
                    'detailed_analysis': detailed_analysis,
                    'analysis_timestamp': datetime.now()
                }
                
                # Display results
                self._display_analysis_results(selected_event, analysis_results)
                
                # Show success feedback in sidebar
                self.sidebar.render_success_state(correlation_result)
                
                # Show success message
                error_handler.show_feedback(
                    FeedbackType.SUCCESS,
                    f"Analysis complete for {selected_event.song_title}!",
                    f"Found {correlation_result.format_percentage()} price change with {correlation_result.confidence_level} confidence."
                )
        
        except Exception as e:
            self._handle_analysis_failure(selected_event, str(e))
    
    def _display_analysis_results(self, selected_event, analysis_results):
        """
        Display the analysis results in the main panel.
        
        Args:
            selected_event: The analyzed drop event
            analysis_results: Dictionary containing all analysis results
        """
        self.main_panel.render_analysis_view(
            drop_event=selected_event,
            chart_figure=analysis_results['chart_figure'],
            correlation_result=analysis_results['correlation_result'],
            detailed_analysis=analysis_results['detailed_analysis']
        )
    
    def _display_cached_results(self, selected_event, cached_results):
        """
        Display cached analysis results.
        
        Args:
            selected_event: The drop event
            cached_results: Cached analysis results
        """
        # Show info about cached results
        cache_time = cached_results['analysis_timestamp']
        error_handler.show_feedback(
            FeedbackType.INFO,
            "Showing cached analysis results",
            f"Analysis performed at {cache_time.strftime('%H:%M:%S')}"
        )
        
        # Display the cached results
        self._display_analysis_results(selected_event, cached_results)
        
        # Show success state in sidebar
        if cached_results['correlation_result']:
            self.sidebar.render_success_state(cached_results['correlation_result'])
    
    def _handle_analysis_failure(self, selected_event, error_message):
        """
        Handle analysis failure with appropriate error display.
        
        Args:
            selected_event: The drop event that failed analysis
            error_message: The error message to display
        """
        self.main_panel.render_error_state(error_message, selected_event)
        self.sidebar.render_error_state(error_message)
        
        # Provide retry option
        if error_handler.create_retry_button("🔄 Retry Analysis", key=f"retry_{selected_event.id}"):
            # Clear cache and retry
            cache_manager.clear_cache("all")
            st.experimental_rerun()
    
    def _show_debug_panel(self):
        """Show debug information panel."""
        with st.expander("🔧 Debug Information", expanded=False):
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**Configuration:**")
                st.json(config.to_dict())
            
            with col2:
                st.markdown("**Cache Statistics:**")
                cache_stats = cache_manager.get_cache_stats()
                st.json(cache_stats)
                
                if st.button("Clear All Cache"):
                    cache_manager.clear_cache("all")
                    st.success("Cache cleared!")
                    st.experimental_rerun()


def main():
    """Application entry point."""
    try:
        dashboard = CulturalAlphaDashboard()
        dashboard.run()
    except Exception as e:
        st.error("🚨 Critical application error occurred")
        st.error(f"Error: {str(e)}")
        
        if st.button("🔄 Restart Application"):
            st.experimental_rerun()


if __name__ == "__main__":
    main()