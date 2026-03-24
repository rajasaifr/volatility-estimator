# Volatility Estimator

A financial analysis web app that computes and compares multiple 
volatility measures on any stock, built with Python and Streamlit.

## What it does

- Fetches real stock price data via Yahoo Finance
- Computes 4 volatility measures side by side:
  - Historical volatility (annualized)
  - Rolling volatility — 20, 60, and 120 day windows
  - EWMA volatility with λ = 0.94 (JPMorgan RiskMetrics standard)
- Marks real macro events (CPI releases, Fed meetings) on the chart
- Measures how volatility changed before vs after each event

## Why these measures

Different windows capture different things. The 20 day window 
reacts fast to sudden shocks. The 120 day window shows structural 
trends. EWMA gives more weight to recent returns using exponential 
decay, making it more responsive than a simple rolling average.

## Tech stack

- Python, Pandas, NumPy
- Streamlit (web interface)
- Plotly (interactive charts)
- yfinance (market data)

## How to run

1. Clone the repo
2. Create a virtual environment and activate it
3. Run pip install -r requirements.txt
4. Add your FRED API key to a .env file as FRED_API_KEY=your_key
5. Run streamlit run app.py

## Project structure

volatility-estimator/
├── app.py              # Streamlit frontend
├── utils/
│   └── volatility.py   # All calculation logic
└── requirements.txt