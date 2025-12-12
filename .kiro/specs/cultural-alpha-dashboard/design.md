# Cultural Alpha Dashboard Design Document

## Overview

The Cultural Alpha dashboard is a Streamlit-based web application that visualizes the correlation between viral music releases mentioning brands and subsequent stock price movements. The application provides an interactive interface for exploring the "Hype Effect" through curated brand-drop events, real-time stock data fetching, and dynamic visualizations.

## Architecture

The application follows a modular architecture with clear separation of concerns:

```
Cultural Alpha Dashboard
├── Streamlit Frontend (UI Layer)
├── Data Layer (Stock & Music Data)
├── Visualization Engine (Plotly Charts)
└── Analysis Engine (Correlation Calculations)
```

### Component Interaction Flow
1. User selects a brand-drop event from the sidebar
2. Market Weaver Engine fetches stock data via yfinance
3. Analysis Engine calculates correlation metrics
4. Visualization Engine renders interactive charts
5. UI updates with results and feedback

## Components and Interfaces

### 1. Streamlit Frontend
- **Sidebar**: Drop event selector with metadata display
- **Main Panel**: Chart visualization and correlation metrics
- **Status Components**: Loading indicators and error messages

### 2. Market Weaver Engine
```python
class MarketWeaverEngine:
    def fetch_stock_data(ticker: str, release_date: datetime, window_days: int = 30) -> pd.DataFrame
    def validate_data_completeness(data: pd.DataFrame, release_date: datetime) -> bool
    def handle_data_errors(error: Exception) -> str
```

### 3. Drop Event Manager
```python
class DropEventManager:
    def get_all_events() -> List[DropEvent]
    def get_event_by_id(event_id: str) -> DropEvent
    def validate_event_data(event: DropEvent) -> bool
```

### 4. Visualization Engine
```python
class VisualizationEngine:
    def create_ripple_chart(stock_data: pd.DataFrame, release_date: datetime) -> plotly.Figure
    def add_release_annotation(fig: plotly.Figure, release_date: datetime) -> plotly.Figure
    def apply_trend_coloring(fig: plotly.Figure, trend_direction: str) -> plotly.Figure
```

### 5. Analysis Engine
```python
class AnalysisEngine:
    def calculate_correlation_score(stock_data: pd.DataFrame, release_date: datetime) -> float
    def determine_trend_direction(before_avg: float, after_avg: float) -> str
    def validate_analysis_window(stock_data: pd.DataFrame, release_date: datetime) -> bool
```

## Data Models

### DropEvent
```python
@dataclass
class DropEvent:
    id: str
    song_title: str
    artist: str
    brand_name: str
    stock_ticker: str
    release_date: datetime
    description: str
```

### StockDataPoint
```python
@dataclass
class StockDataPoint:
    date: datetime
    adjusted_close: float
    ticker: str
```

### CorrelationResult
```python
@dataclass
class CorrelationResult:
    percentage_change: float
    trend_direction: str  # "up" or "down"
    before_period_avg: float
    after_period_avg: float
    confidence_level: str
```

### Curated Drop Events Dataset
```python
BRAND_DROP_EVENTS = [
    DropEvent("sicko-mode-nike", "Sicko Mode", "Travis Scott", "Nike", "NKE", datetime(2018, 8, 3), "Travis Scott's hit featuring Nike references"),
    DropEvent("tom-ford-el", "Tom Ford", "Jay-Z", "Tom Ford (Estee Lauder)", "EL", datetime(2013, 7, 4), "Jay-Z's luxury brand anthem"),
    DropEvent("versace-migos", "Versace", "Migos", "Capri Holdings", "CPRI", datetime(2013, 7, 8), "Migos' viral Versace celebration"),
    # Additional 7-17 events to reach 10-20 total
]
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system-essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property Reflection

After analyzing all acceptance criteria, several properties can be consolidated to eliminate redundancy:
- Properties 3.3 and 3.4 (green/red coloring based on price direction) can be combined into a single comprehensive coloring property
- Properties 4.3 and 4.4 (correlation score coloring) can be combined with the above into a unified trend-based coloring property
- Properties 2.1 and 2.4 (data fetching and validation) can be combined into a comprehensive data retrieval property

### Core Properties

**Property 1: Drop event selection displays complete metadata**
*For any* valid drop event selection, the dashboard should display all required metadata fields (song title, artist, brand name, stock ticker, and release date)
**Validates: Requirements 1.2**

**Property 2: Data fetching retrieves correct time window**
*For any* drop event with a valid release date, the Market Weaver Engine should fetch stock data spanning exactly 30 days before and 30 days after the release date, and the dataset should include the release date
**Validates: Requirements 2.1, 2.4**

**Property 3: Chart visualization includes release date annotation**
*For any* valid stock dataset and release date, the Ripple Chart should display a vertical dotted line annotation positioned exactly at the release date
**Validates: Requirements 3.2**

**Property 4: Trend-based coloring consistency**
*For any* stock price trend (increase or decrease after release), the system should apply consistent coloring: green for increases, red for decreases, across both chart lines and correlation score displays
**Validates: Requirements 3.3, 3.4, 4.3, 4.4**

**Property 5: Correlation calculation accuracy**
*For any* stock dataset with sufficient data, the correlation score should accurately represent the percentage change between the average price 7 days before release and 7 days after release
**Validates: Requirements 4.1**

**Property 6: Error handling preserves system stability**
*For any* error condition (network issues, invalid tickers, service unavailability), the system should display appropriate error messages while maintaining application responsiveness
**Validates: Requirements 5.1, 5.2, 5.4**

**Property 7: Data window adaptation**
*For any* date range that extends beyond available market data, the system should automatically adjust the analysis window to use available data without failing
**Validates: Requirements 5.3**

**Property 8: Interactive chart features**
*For any* generated chart, hover tooltips should provide date and price information for all data points
**Validates: Requirements 3.5**

**Property 9: Loading feedback provision**
*For any* data fetching or processing operation, the system should display appropriate loading indicators or status feedback
**Validates: Requirements 2.5, 6.5**

**Property 10: Insufficient data handling**
*For any* scenario where insufficient data exists for 7-day correlation calculation, the system should display an appropriate message instead of failing
**Validates: Requirements 4.5**

## Error Handling

### Data Fetching Errors
- **Network Connectivity**: Graceful degradation with retry suggestions
- **Invalid Tickers**: Error logging with user notification
- **Service Unavailability**: Clear messaging with alternative actions
- **Date Range Issues**: Automatic window adjustment

### Data Processing Errors
- **Insufficient Data**: Informative messages for incomplete datasets
- **Calculation Failures**: Fallback to available data with warnings
- **Validation Errors**: Clear error reporting with suggested corrections

### UI Error States
- **Loading Failures**: Error boundaries with recovery options
- **Rendering Issues**: Fallback displays with diagnostic information
- **State Management**: Consistent error state handling across components

## Testing Strategy

### Dual Testing Approach
The Cultural Alpha dashboard will implement both unit testing and property-based testing to ensure comprehensive coverage:

- **Unit tests** verify specific examples, edge cases, and error conditions
- **Property tests** verify universal properties that should hold across all inputs
- Together they provide comprehensive coverage: unit tests catch concrete bugs, property tests verify general correctness

### Unit Testing
Unit tests will focus on:
- Specific drop event examples (e.g., "Sicko Mode" Nike correlation)
- Edge cases like market holidays, weekends, and data gaps
- Error conditions with known invalid inputs
- Integration points between Streamlit components and data engines

### Property-Based Testing
Property-based testing will use **Hypothesis** as the testing framework, with each test configured to run a minimum of 100 iterations.

Each property-based test will be tagged with comments explicitly referencing the correctness property from this design document using the format: '**Feature: cultural-alpha-dashboard, Property {number}: {property_text}**'

Property tests will validate:
- Data fetching behavior across random date ranges and tickers
- Correlation calculations with generated stock price datasets
- Chart rendering with various data patterns
- Error handling with simulated failure conditions
- UI state management across different user interaction sequences

### Test Data Generation
Smart generators will be implemented to:
- Generate realistic stock price movements within market constraints
- Create valid drop events with proper date ranges
- Simulate various error conditions systematically
- Generate edge cases like market closures and data gaps

### Testing Requirements
- All new functionality must include both unit and property-based tests
- Tests must validate real functionality without mocks where possible
- Property tests must implement only the numbered properties specified in this document
- Each correctness property must be implemented by a single property-based test
- Test failures must be investigated and resolved before task completion
