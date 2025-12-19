"""
Database Module - Handles database operations
"""
import sqlite3
from datetime import datetime
from config import DATABASE_PATH

class Database:
    """Database operations for stock data storage"""
    
    def __init__(self):
        self.db_path = DATABASE_PATH
        self._init_database()
    
    def _init_database(self):
        """Initialize database tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Stock data table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS stock_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT NOT NULL,
                date DATETIME NOT NULL,
                open REAL,
                high REAL,
                low REAL,
                close REAL,
                volume INTEGER,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(symbol, date)
            )
        ''')
        
        # Stock analysis table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS stock_analysis (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                price REAL,
                signal TEXT,
                rsi REAL,
                sma_short REAL,
                sma_long REAL,
                macd REAL,
                macd_signal REAL,
                bb_upper REAL,
                bb_lower REAL,
                support REAL,
                resistance REAL
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def save_stock_data(self, symbol, data):
        """
        Save stock OHLCV data to database
        
        Args:
            symbol: Stock symbol
            data: pandas DataFrame with OHLCV data
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        for date, row in data.iterrows():
            # Convert pandas Timestamp to string format for SQLite
            if hasattr(date, 'strftime'):
                date_str = date.strftime('%Y-%m-%d %H:%M:%S')
            else:
                date_str = str(date)
            
            cursor.execute('''
                INSERT OR REPLACE INTO stock_data 
                (symbol, date, open, high, low, close, volume)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                symbol,
                date_str,
                float(row['Open']),
                float(row['High']),
                float(row['Low']),
                float(row['Close']),
                int(row['Volume'])
            ))
        
        conn.commit()
        conn.close()
    
    def save_analysis(self, symbol, price, signal, indicators):
        """
        Save technical analysis results
        
        Args:
            symbol: Stock symbol
            price: Current price
            signal: Trading signal
            indicators: Dictionary with indicator values
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO stock_analysis 
            (symbol, price, signal, rsi, sma_short, sma_long, macd, macd_signal, 
             bb_upper, bb_lower, support, resistance)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            symbol,
            price,
            signal,
            indicators.get('rsi'),
            indicators.get('sma_short'),
            indicators.get('sma_long'),
            indicators.get('macd'),
            indicators.get('macd_signal'),
            indicators.get('bb_upper'),
            indicators.get('bb_lower'),
            indicators.get('support'),
            indicators.get('resistance')
        ))
        
        conn.commit()
        conn.close()
    
    def get_latest_analysis(self, symbol):
        """
        Get latest analysis for a symbol
        
        Args:
            symbol: Stock symbol
        
        Returns:
            dict: Latest analysis data or None
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM stock_analysis
            WHERE symbol = ?
            ORDER BY timestamp DESC
            LIMIT 1
        ''', (symbol,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row is None:
            return None
        
        return {
            'id': row[0],
            'symbol': row[1],
            'timestamp': row[2],
            'price': row[3],
            'signal': row[4],
            'rsi': row[5],
            'sma_short': row[6],
            'sma_long': row[7],
            'macd': row[8],
            'macd_signal': row[9],
            'bb_upper': row[10],
            'bb_lower': row[11],
            'support': row[12],
            'resistance': row[13]
        }

