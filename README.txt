Real-Time Stock Market Analysis and Alert System
==================================================

Project Overview
----------------
This is a real-time stock market analysis system that monitors live stock prices,
performs technical analysis using mathematical formulas, and generates buy/sell
alerts based on predefined rules. The system does not use machine learning, only
rule-based algorithms and technical indicators.

Features
--------
- Real-time stock price fetching from Yahoo Finance API
- Technical indicator calculations (SMA, EMA, RSI, MACD, Bollinger Bands)
- Support and resistance level detection
- Rule-based buy/sell/hold signal generation
- Alert system with cooldown mechanism to prevent duplicate alerts
- Interactive charts and visualizations
- Web-based dashboard interface

Technology Stack
----------------
- Python 3.x
- Flask (Web Framework)
- Pandas and NumPy (Data Processing)
- yfinance (Stock Data API)
- Plotly (Chart Visualization)
- SQLite (Database)
- HTML, CSS, JavaScript (Frontend)
- Font Awesome (Icons)

Installation
------------
1. Make sure you have Python 3.7 or higher installed

2. Install required packages:
   pip install -r requirements.txt

3. The system uses SQLite database which will be created automatically
   on first run (stock_market.db)

Running the Application
-----------------------
1. Start the Flask server:
   python app.py

2. Open your web browser and navigate to:
   http://localhost:5000

3. Enter a stock symbol (e.g., AAPL, GOOGL, MSFT, TSLA) in the search box
   and click "Analyze"

4. View the analysis results, indicators, charts, and alerts

Project Structure
-----------------
app.py                    - Main Flask application
config.py                 - Configuration settings
data_fetcher.py           - Stock data fetching module
technical_indicators.py   - Technical indicator calculations
decision_engine.py        - Rule-based signal generation
alert_system.py           - Alert management system
database.py               - Database operations
templates/index.html      - Main web page
static/css/style.css      - Styling
static/js/main.js         - Frontend JavaScript
requirements.txt          - Python dependencies
stock_market.db           - SQLite database (created automatically)

Technical Indicators
--------------------
- SMA (Simple Moving Average): 20-day and 50-day periods
- EMA (Exponential Moving Average): 12-day and 26-day periods
- RSI (Relative Strength Index): 14-day period
- MACD (Moving Average Convergence Divergence)
- Bollinger Bands: 20-day period with 2 standard deviations
- Support and Resistance levels

Trading Rules
-------------
The system generates signals based on multiple rules:

Buy Signal Conditions:
- RSI below 30 (oversold)
- Price above support level
- Short-term MA above long-term MA
- MACD above signal line
- Price below lower Bollinger Band

Sell Signal Conditions:
- RSI above 70 (overbought)
- Price below resistance level
- Short-term MA below long-term MA
- MACD below signal line
- Price above upper Bollinger Band

The system uses a scoring mechanism where buy and sell conditions
are weighted, and a signal is generated when the score threshold
is met (minimum 3 points).

Alert System
------------
- Alerts are generated automatically when BUY or SELL signals are detected
- Cooldown period of 5 minutes prevents duplicate alerts for the same signal
- Alerts are stored in the database and displayed in the alerts panel
- Different signal types (BUY/SELL) can trigger alerts independently

Database
--------
The system uses SQLite database with the following tables:
- stock_data: Historical OHLCV data
- stock_analysis: Technical analysis results
- alerts: Generated trading alerts
- alert_cooldown: Cooldown tracking for alerts

Configuration
-------------
Edit config.py to adjust:
- Technical indicator parameters (SMA periods, RSI period, etc.)
- Alert cooldown duration
- API timeout settings
- Flask server host and port

Limitations
----------
- Cannot adapt automatically to market changes
- Rule tuning may be required for optimal performance
- No future prediction, only analysis of current and historical data
- Dependent on Yahoo Finance API availability
- Free API may have rate limits

Notes
-----
- The system uses Font Awesome icons (not emoji/AI symbols)
- Charts are interactive and can be zoomed/panned
- Data is cached for 60 seconds to reduce API calls
- The interface uses a modern color scheme (blue/purple gradient)

Support
-------
For issues or questions, check the code comments in each module.
The system is designed to be easily extensible with additional
indicators or trading rules.

