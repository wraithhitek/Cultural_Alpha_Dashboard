"""
Error Handler and User Feedback System

This module provides centralized error handling and user feedback
for the Cultural Alpha dashboard.
"""

import streamlit as st
import logging
from typing import Optional, Dict, Any, Callable
from enum import Enum
import traceback
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from ui.color_system import ColorSystem


class ErrorType(Enum):
    """Enumeration of error types for categorized handling."""
    NETWORK_ERROR = "network"
    DATA_ERROR = "data"
    VALIDATION_ERROR = "validation"
    API_ERROR = "api"
    PROCESSING_ERROR = "processing"
    UNKNOWN_ERROR = "unknown"


class FeedbackType(Enum):
    """Enumeration of feedback types for user notifications."""
    SUCCESS = "success"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"


class ErrorHandler:
    """
    Centralized error handling and user feedback system.
    
    This class provides consistent error handling, user-friendly error messages,
    and feedback mechanisms across the Cultural Alpha dashboard.
    """
    
    def __init__(self):
        """Initialize the Error Handler."""
        self.logger = logging.getLogger(__name__)
        self.color_system = ColorSystem()
        
        # Error message templates
        self.error_messages = {
            ErrorType.NETWORK_ERROR: {
                "title": "🌐 Network Connection Issue",
                "message": "Unable to connect to data services. Please check your internet connection and try again.",
                "suggestions": [
                    "Check your internet connection",
                    "Try refreshing the page",
                    "Wait a moment and retry the operation"
                ]
            },
            ErrorType.DATA_ERROR: {
                "title": "📊 Data Unavailable",
                "message": "The requested stock data is not available or incomplete.",
                "suggestions": [
                    "Try selecting a different brand-drop event",
                    "Check if the stock ticker is valid",
                    "Some older events may have limited data availability"
                ]
            },
            ErrorType.VALIDATION_ERROR: {
                "title": "⚠️ Invalid Input",
                "message": "The provided input contains invalid or missing information.",
                "suggestions": [
                    "Verify all required fields are filled",
                    "Check that dates are in the correct format",
                    "Ensure stock tickers are valid symbols"
                ]
            },
            ErrorType.API_ERROR: {
                "title": "🔌 Service Unavailable",
                "message": "The external data service is temporarily unavailable.",
                "suggestions": [
                    "Wait a few minutes and try again",
                    "The service may be experiencing high traffic",
                    "Try selecting a different event if the issue persists"
                ]
            },
            ErrorType.PROCESSING_ERROR: {
                "title": "⚙️ Processing Error",
                "message": "An error occurred while processing your request.",
                "suggestions": [
                    "Try the operation again",
                    "Select a different analysis window",
                    "Contact support if the issue continues"
                ]
            },
            ErrorType.UNKNOWN_ERROR: {
                "title": "❓ Unexpected Error",
                "message": "An unexpected error occurred. Please try again.",
                "suggestions": [
                    "Refresh the page and try again",
                    "Try selecting a different event",
                    "Contact support if the problem persists"
                ]
            }
        }
    
    def handle_error(
        self, 
        error: Exception, 
        context: str = "",
        show_details: bool = False
    ) -> ErrorType:
        """
        Handle an error with appropriate logging and user feedback.
        
        Args:
            error: The exception that occurred
            context: Additional context about where the error occurred
            show_details: Whether to show technical details to the user
            
        Returns:
            ErrorType: The categorized error type
        """
        # Categorize the error
        error_type = self._categorize_error(error)
        
        # Log the error
        self._log_error(error, error_type, context)
        
        # Show user-friendly error message
        self._show_error_message(error_type, error, context, show_details)
        
        return error_type
    
    def _categorize_error(self, error: Exception) -> ErrorType:
        """
        Categorize an error based on its type and message.
        
        Args:
            error: The exception to categorize
            
        Returns:
            ErrorType: The categorized error type
        """
        error_str = str(error).lower()
        error_type_name = type(error).__name__.lower()
        
        # Network-related errors
        if any(keyword in error_str for keyword in ["network", "connection", "timeout", "unreachable"]):
            return ErrorType.NETWORK_ERROR
        
        if any(keyword in error_type_name for keyword in ["connection", "timeout", "network"]):
            return ErrorType.NETWORK_ERROR
        
        # Data-related errors
        if any(keyword in error_str for keyword in ["no data", "empty", "not found", "invalid ticker"]):
            return ErrorType.DATA_ERROR
        
        if any(keyword in error_type_name for keyword in ["keyerror", "indexerror", "valueerror"]):
            return ErrorType.DATA_ERROR
        
        # API-related errors
        if any(keyword in error_str for keyword in ["api", "service unavailable", "rate limit", "403", "404", "500", "503"]):
            return ErrorType.API_ERROR
        
        # Validation errors
        if any(keyword in error_str for keyword in ["validation", "invalid", "missing", "required"]):
            return ErrorType.VALIDATION_ERROR
        
        # Processing errors
        if any(keyword in error_str for keyword in ["calculation", "processing", "analysis"]):
            return ErrorType.PROCESSING_ERROR
        
        # Default to unknown error
        return ErrorType.UNKNOWN_ERROR
    
    def _log_error(self, error: Exception, error_type: ErrorType, context: str) -> None:
        """
        Log the error with appropriate level and details.
        
        Args:
            error: The exception that occurred
            error_type: The categorized error type
            context: Additional context information
        """
        log_message = f"[{error_type.value.upper()}] {context}: {str(error)}"
        
        if error_type in [ErrorType.NETWORK_ERROR, ErrorType.API_ERROR]:
            self.logger.warning(log_message)
        elif error_type == ErrorType.DATA_ERROR:
            self.logger.info(log_message)
        else:
            self.logger.error(log_message)
            self.logger.error(f"Traceback: {traceback.format_exc()}")
    
    def _show_error_message(
        self, 
        error_type: ErrorType, 
        error: Exception, 
        context: str,
        show_details: bool
    ) -> None:
        """
        Show a user-friendly error message in the Streamlit interface.
        
        Args:
            error_type: The categorized error type
            error: The original exception
            context: Additional context information
            show_details: Whether to show technical details
        """
        error_info = self.error_messages[error_type]
        
        # Main error message
        st.error(f"**{error_info['title']}**")
        st.markdown(error_info['message'])
        
        # Suggestions
        if error_info['suggestions']:
            st.markdown("**💡 Suggestions:**")
            for suggestion in error_info['suggestions']:
                st.markdown(f"- {suggestion}")
        
        # Technical details (if requested)
        if show_details:
            with st.expander("🔧 Technical Details"):
                st.code(f"Error Type: {type(error).__name__}")
                st.code(f"Error Message: {str(error)}")
                if context:
                    st.code(f"Context: {context}")
    
    def show_feedback(
        self, 
        feedback_type: FeedbackType, 
        message: str,
        details: Optional[str] = None,
        duration: Optional[int] = None
    ) -> None:
        """
        Show user feedback with appropriate styling.
        
        Args:
            feedback_type: Type of feedback to show
            message: Main feedback message
            details: Optional additional details
            duration: Optional duration for temporary messages
        """
        if feedback_type == FeedbackType.SUCCESS:
            st.success(f"✅ {message}")
        elif feedback_type == FeedbackType.INFO:
            st.info(f"ℹ️ {message}")
        elif feedback_type == FeedbackType.WARNING:
            st.warning(f"⚠️ {message}")
        elif feedback_type == FeedbackType.ERROR:
            st.error(f"❌ {message}")
        
        if details:
            st.markdown(f"*{details}*")
    
    def create_retry_button(
        self, 
        label: str = "🔄 Retry",
        key: Optional[str] = None,
        callback: Optional[Callable] = None
    ) -> bool:
        """
        Create a retry button for error recovery.
        
        Args:
            label: Button label
            key: Unique key for the button
            callback: Optional callback function to execute on retry
            
        Returns:
            bool: True if button was clicked
        """
        if st.button(label, key=key):
            if callback:
                try:
                    callback()
                    self.show_feedback(FeedbackType.SUCCESS, "Operation retried successfully")
                    return True
                except Exception as e:
                    self.handle_error(e, "Retry operation failed")
                    return False
            return True
        return False
    
    def with_error_handling(self, operation: Callable, context: str = "", show_details: bool = False):
        """
        Decorator-like function to wrap operations with error handling.
        
        Args:
            operation: The operation to execute
            context: Context description for error logging
            show_details: Whether to show technical details on error
            
        Returns:
            The result of the operation or None if an error occurred
        """
        try:
            return operation()
        except Exception as e:
            self.handle_error(e, context, show_details)
            return None
    
    def create_error_boundary(self, content_func: Callable, fallback_content: Optional[Callable] = None):
        """
        Create an error boundary that catches and handles errors in content rendering.
        
        Args:
            content_func: Function that renders the main content
            fallback_content: Optional function that renders fallback content on error
        """
        try:
            content_func()
        except Exception as e:
            self.handle_error(e, "Content rendering error")
            
            if fallback_content:
                try:
                    fallback_content()
                except Exception as fallback_error:
                    self.handle_error(fallback_error, "Fallback content rendering error")
                    st.error("Unable to render content. Please refresh the page.")
            else:
                st.error("Content unavailable. Please try refreshing the page.")


class LoadingManager:
    """
    Manager for loading states and progress indicators.
    
    This class provides consistent loading feedback across the application.
    """
    
    def __init__(self):
        """Initialize the Loading Manager."""
        self.color_system = ColorSystem()
    
    def show_loading(
        self, 
        message: str = "Loading...",
        progress_steps: Optional[list] = None
    ):
        """
        Show a loading indicator with optional progress steps.
        
        Args:
            message: Loading message to display
            progress_steps: Optional list of progress step descriptions
        """
        with st.spinner(message):
            if progress_steps:
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                for i, step in enumerate(progress_steps):
                    status_text.text(step)
                    progress_bar.progress((i + 1) / len(progress_steps))
                    # In real usage, this would be controlled by actual progress
                
                status_text.text("Complete!")
    
    def create_progress_tracker(self, total_steps: int, description: str = "Processing"):
        """
        Create a progress tracker for long-running operations.
        
        Args:
            total_steps: Total number of steps in the operation
            description: Description of the operation
            
        Returns:
            Tuple of (progress_bar, status_text) for updating progress
        """
        st.markdown(f"### {description}")
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        return progress_bar, status_text
    
    def update_progress(self, progress_bar, status_text, current_step: int, total_steps: int, step_description: str):
        """
        Update progress indicators.
        
        Args:
            progress_bar: Streamlit progress bar component
            status_text: Streamlit text component for status
            current_step: Current step number (0-based)
            total_steps: Total number of steps
            step_description: Description of current step
        """
        progress = (current_step + 1) / total_steps
        progress_bar.progress(progress)
        status_text.text(f"Step {current_step + 1}/{total_steps}: {step_description}")


# Global instances for easy access
error_handler = ErrorHandler()
loading_manager = LoadingManager()