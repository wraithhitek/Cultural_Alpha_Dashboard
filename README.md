# The Cultural Alpha Dashboard

A Streamlit application that visualizes the "Hype Effect" of viral music on stock market performance.

## Overview

The Cultural Alpha dashboard analyzes correlations between viral music releases mentioning specific brands and subsequent stock price movements. Explore how songs like "Sicko Mode" (Nike), "Tom Ford" (Estee Lauder), and "Versace" (Capri Holdings) may influence stock performance.

## Features

- 🎵 Curated brand-drop events from popular songs
- 📈 Real-time stock data fetching with yfinance
- 📊 Interactive Plotly visualizations
- 🔍 Correlation analysis and metrics
- 🎨 Trend-based coloring (green for gains, red for losses)

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
streamlit run app.py
```

## Project Structure

```
cultural-alpha-dashboard/
├── app.py                 # Main Streamlit application
├── requirements.txt       # Python dependencies
├── src/
│   ├── models/           # Data models
│   ├── engines/          # Core engines (Market Weaver, Analysis, Visualization)
│   └── ui/               # UI components
└── tests/                # Test suite
```

## Tech Stack

- **Frontend**: Streamlit
- **Financial Data**: yfinance
- **Visualization**: Plotly Express
- **Testing**: Hypothesis (Property-Based Testing)