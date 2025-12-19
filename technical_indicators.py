"""
Technical Indicators Module - Calculates various technical indicators
"""
import pandas as pd
import numpy as np

class TechnicalIndicators:
    """Calculates technical indicators for stock analysis"""
    
    @staticmethod
    def calculate_sma(data, period):
        """
        Calculate Simple Moving Average
        
        Args:
            data: pandas Series with price data
            period: Number of periods for SMA
        
        Returns:
            pandas Series with SMA values
        """
        return data.rolling(window=period).mean()
    
    @staticmethod
    def calculate_ema(data, period):
        """
        Calculate Exponential Moving Average
        
        Args:
            data: pandas Series with price data
            period: Number of periods for EMA
        
        Returns:
            pandas Series with EMA values
        """
        return data.ewm(span=period, adjust=False).mean()
    
    @staticmethod
    def calculate_rsi(data, period=14):
        """
        Calculate Relative Strength Index (RSI)
        
        Args:
            data: pandas Series with closing prices
            period: Number of periods for RSI calculation (default: 14)
        
        Returns:
            pandas Series with RSI values (0-100)
        """
        delta = data.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        return rsi
    
    @staticmethod
    def calculate_macd(data, fast_period=12, slow_period=26, signal_period=9):
        """
        Calculate MACD (Moving Average Convergence Divergence)
        
        Args:
            data: pandas Series with closing prices
            fast_period: Fast EMA period (default: 12)
            slow_period: Slow EMA period (default: 26)
            signal_period: Signal line EMA period (default: 9)
        
        Returns:
            dict with 'macd', 'signal', and 'histogram' Series
        """
        ema_fast = TechnicalIndicators.calculate_ema(data, fast_period)
        ema_slow = TechnicalIndicators.calculate_ema(data, slow_period)
        
        macd = ema_fast - ema_slow
        signal = TechnicalIndicators.calculate_ema(macd, signal_period)
        histogram = macd - signal
        
        return {
            'macd': macd,
            'signal': signal,
            'histogram': histogram
        }
    
    @staticmethod
    def calculate_bollinger_bands(data, period=20, std_dev=2):
        """
        Calculate Bollinger Bands
        
        Args:
            data: pandas Series with closing prices
            period: Number of periods for moving average (default: 20)
            std_dev: Number of standard deviations (default: 2)
        
        Returns:
            dict with 'upper', 'middle', and 'lower' bands
        """
        sma = TechnicalIndicators.calculate_sma(data, period)
        std = data.rolling(window=period).std()
        
        upper_band = sma + (std * std_dev)
        lower_band = sma - (std * std_dev)
        
        return {
            'upper': upper_band,
            'middle': sma,
            'lower': lower_band
        }
    
    @staticmethod
    def calculate_support_resistance(data, window=20):
        """
        Calculate Support and Resistance levels
        
        Args:
            data: pandas DataFrame with High and Low prices
            window: Window size for local min/max detection
        
        Returns:
            dict with 'support' and 'resistance' levels
        """
        high = data['High']
        low = data['Low']
        
        # Find local maxima (resistance) and minima (support)
        resistance = high.rolling(window=window).max()
        support = low.rolling(window=window).min()
        
        # Get recent levels
        recent_resistance = resistance.iloc[-window:].max()
        recent_support = support.iloc[-window:].min()
        
        return {
            'support': recent_support,
            'resistance': recent_resistance
        }
    
    @staticmethod
    def calculate_all_indicators(data, config):
        """
        Calculate all technical indicators for a stock
        
        Args:
            data: pandas DataFrame with OHLCV data
            config: Configuration object with indicator parameters
        
        Returns:
            dict with all calculated indicators
        """
        close = data['Close']
        
        indicators = {
            'sma_short': TechnicalIndicators.calculate_sma(close, config.SMA_SHORT_PERIOD),
            'sma_long': TechnicalIndicators.calculate_sma(close, config.SMA_LONG_PERIOD),
            'ema_short': TechnicalIndicators.calculate_ema(close, config.EMA_SHORT_PERIOD),
            'ema_long': TechnicalIndicators.calculate_ema(close, config.EMA_LONG_PERIOD),
            'rsi': TechnicalIndicators.calculate_rsi(close, config.RSI_PERIOD),
            'macd': TechnicalIndicators.calculate_macd(
                close, 
                config.EMA_SHORT_PERIOD, 
                config.EMA_LONG_PERIOD, 
                config.MACD_SIGNAL_PERIOD
            ),
            'bollinger': TechnicalIndicators.calculate_bollinger_bands(
                close, 
                config.BOLLINGER_PERIOD, 
                config.BOLLINGER_STD
            ),
            'support_resistance': TechnicalIndicators.calculate_support_resistance(data)
        }
        
        return indicators

