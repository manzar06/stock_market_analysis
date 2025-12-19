"""
Data Fetcher Module - Fetches real-time stock data from Yahoo Finance
"""
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
import time

class StockDataFetcher:
    """Fetches stock market data from Yahoo Finance API"""
    
    def __init__(self):
        self.cache = {}
        self.cache_timeout = 60  # Cache for 60 seconds
    
    def get_stock_data(self, symbol, period='1mo', interval='1d'):
        """
        Fetch stock data for a given symbol
        
        Args:
            symbol: Stock ticker symbol (e.g., 'AAPL', 'GOOGL')
            period: Time period (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
            interval: Data interval (1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo, 3mo)
        
        Returns:
            pandas DataFrame with OHLCV data
        """
        cache_key = f"{symbol}_{period}_{interval}"
        current_time = time.time()
        
        # Check cache
        if cache_key in self.cache:
            cached_data, cache_timestamp = self.cache[cache_key]
            if current_time - cache_timestamp < self.cache_timeout:
                return cached_data
        
        try:
            ticker = yf.Ticker(symbol)
            data = ticker.history(period=period, interval=interval)
            
            if data.empty:
                raise ValueError(f"No data available for symbol: {symbol}")
            
            # Store in cache
            self.cache[cache_key] = (data, current_time)
            
            return data
        except Exception as e:
            print(f"Error fetching data for {symbol}: {str(e)}")
            raise
    
    def get_current_price(self, symbol):
        """
        Get current/latest stock price
        
        Args:
            symbol: Stock ticker symbol
        
        Returns:
            float: Current stock price
        """
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            current_price = info.get('currentPrice') or info.get('regularMarketPrice')
            
            if current_price is None:
                # Fallback: get from latest data
                data = self.get_stock_data(symbol, period='1d', interval='1m')
                if not data.empty:
                    current_price = data['Close'].iloc[-1]
                else:
                    raise ValueError(f"Could not fetch current price for {symbol}")
            
            return float(current_price)
        except Exception as e:
            print(f"Error fetching current price for {symbol}: {str(e)}")
            raise
    
    def get_stock_info(self, symbol):
        """
        Get stock information
        
        Args:
            symbol: Stock ticker symbol
        
        Returns:
            dict: Stock information
        """
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            
            return {
                'symbol': symbol,
                'name': info.get('longName', symbol),
                'sector': info.get('sector', 'N/A'),
                'industry': info.get('industry', 'N/A'),
                'market_cap': info.get('marketCap', 0),
                'volume': info.get('volume', 0),
                'current_price': info.get('currentPrice') or info.get('regularMarketPrice', 0)
            }
        except Exception as e:
            print(f"Error fetching stock info for {symbol}: {str(e)}")
            return {
                'symbol': symbol,
                'name': symbol,
                'sector': 'N/A',
                'industry': 'N/A',
                'market_cap': 0,
                'volume': 0,
                'current_price': 0
            }
    
    def get_top_stocks(self, category='gainers', limit=10):
        """
        Get top performing stocks
        
        Args:
            category: 'gainers', 'losers', or 'active'
            limit: Number of stocks to return
        
        Returns:
            list: List of stock dictionaries
        """
        try:
            import yfinance as yf
            
            # Popular stock symbols for demonstration
            popular_symbols = [
                'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'META', 'TSLA', 'NVDA', 'JPM',
                'V', 'JNJ', 'WMT', 'PG', 'MA', 'UNH', 'HD', 'DIS', 'BAC', 'XOM',
                'CVX', 'ABBV', 'PFE', 'KO', 'PEP', 'AVGO', 'COST', 'MRK', 'TMO',
                'ABT', 'ACN', 'NFLX', 'ADBE', 'CRM', 'AMD', 'INTC', 'QCOM'
            ]
            
            top_stocks = []
            
            for symbol in popular_symbols[:limit*2]:  # Check more to get valid ones
                try:
                    ticker = yf.Ticker(symbol)
                    info = ticker.info
                    
                    current_price = info.get('currentPrice') or info.get('regularMarketPrice')
                    previous_close = info.get('previousClose')
                    
                    if current_price and previous_close:
                        change = current_price - previous_close
                        change_percent = (change / previous_close) * 100
                        volume = info.get('volume', 0)
                        
                        stock_data = {
                            'symbol': symbol,
                            'name': info.get('shortName', symbol),
                            'price': round(current_price, 2),
                            'change': round(change, 2),
                            'change_percent': round(change_percent, 2),
                            'volume': volume
                        }
                        
                        if category == 'gainers' and change_percent > 0:
                            top_stocks.append(stock_data)
                        elif category == 'losers' and change_percent < 0:
                            top_stocks.append(stock_data)
                        elif category == 'active':
                            top_stocks.append(stock_data)
                        
                        if len(top_stocks) >= limit:
                            break
                except:
                    continue
            
            # Sort based on category
            if category == 'gainers':
                top_stocks.sort(key=lambda x: x['change_percent'], reverse=True)
            elif category == 'losers':
                top_stocks.sort(key=lambda x: x['change_percent'])
            elif category == 'active':
                top_stocks.sort(key=lambda x: x['volume'], reverse=True)
            
            return top_stocks[:limit]
        except Exception as e:
            print(f"Error fetching top stocks: {str(e)}")
            return []
    
    def get_popular_stocks(self):
        """
        Get list of popular stocks for quick access
        
        Returns:
            list: List of popular stock symbols with names
        """
        popular = [
            {'symbol': 'AAPL', 'name': 'Apple Inc.'},
            {'symbol': 'MSFT', 'name': 'Microsoft Corporation'},
            {'symbol': 'GOOGL', 'name': 'Alphabet Inc.'},
            {'symbol': 'AMZN', 'name': 'Amazon.com Inc.'},
            {'symbol': 'META', 'name': 'Meta Platforms Inc.'},
            {'symbol': 'TSLA', 'name': 'Tesla Inc.'},
            {'symbol': 'NVDA', 'name': 'NVIDIA Corporation'},
            {'symbol': 'JPM', 'name': 'JPMorgan Chase & Co.'},
            {'symbol': 'V', 'name': 'Visa Inc.'},
            {'symbol': 'JNJ', 'name': 'Johnson & Johnson'},
            {'symbol': 'WMT', 'name': 'Walmart Inc.'},
            {'symbol': 'PG', 'name': 'Procter & Gamble Co.'},
            {'symbol': 'MA', 'name': 'Mastercard Inc.'},
            {'symbol': 'UNH', 'name': 'UnitedHealth Group Inc.'},
            {'symbol': 'HD', 'name': 'The Home Depot Inc.'},
            {'symbol': 'DIS', 'name': 'The Walt Disney Company'},
            {'symbol': 'BAC', 'name': 'Bank of America Corp.'},
            {'symbol': 'XOM', 'name': 'Exxon Mobil Corporation'},
            {'symbol': 'NFLX', 'name': 'Netflix Inc.'},
            {'symbol': 'ADBE', 'name': 'Adobe Inc.'}
        ]
        return popular
    
    def search_stocks(self, query):
        """
        Search for stocks by symbol or name
        
        Args:
            query: Search query
        
        Returns:
            list: List of matching stocks
        """
        query = query.upper().strip()
        if not query:
            return []
        
        # Get popular stocks and filter
        popular = self.get_popular_stocks()
        results = []
        
        for stock in popular:
            if query in stock['symbol'] or query in stock['name'].upper():
                results.append(stock)
        
        # Also try to get info for the query if it's a valid symbol
        if len(query) <= 5:  # Likely a symbol
            try:
                info = self.get_stock_info(query)
                if info['name'] != query:  # Valid stock found
                    results.insert(0, {
                        'symbol': info['symbol'],
                        'name': info['name']
                    })
            except:
                pass
        
        return results[:10]  # Limit to 10 results

