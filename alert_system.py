"""
Alert System - Manages buy/sell alerts with cooldown logic
"""
import sqlite3
from datetime import datetime, timedelta
from config import DATABASE_PATH, ALERT_COOLDOWN, ENABLE_EMAIL_ALERTS, ALERT_EMAIL_RECIPIENTS

class AlertSystem:
    """Manages stock trading alerts with cooldown mechanism"""
    
    def __init__(self):
        self.db_path = DATABASE_PATH
        self.cooldown_seconds = ALERT_COOLDOWN
        self._init_database()
    
    def _init_database(self):
        """Initialize database tables for alerts"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT NOT NULL,
                signal TEXT NOT NULL,
                price REAL NOT NULL,
                message TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                acknowledged INTEGER DEFAULT 0
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS alert_cooldown (
                symbol TEXT PRIMARY KEY,
                last_alert_time DATETIME,
                last_signal TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def should_alert(self, symbol, signal):
        """
        Check if alert should be sent (cooldown logic)
        
        Args:
            symbol: Stock symbol
            signal: Signal type (BUY/SELL)
        
        Returns:
            bool: True if alert should be sent
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT last_alert_time, last_signal 
            FROM alert_cooldown 
            WHERE symbol = ?
        ''', (symbol,))
        
        result = cursor.fetchone()
        conn.close()
        
        if result is None:
            return True
        
        last_alert_time_str, last_signal = result
        
        if last_signal != signal:
            # Different signal type, allow alert
            return True
        
        # Check cooldown period
        last_alert_time = datetime.fromisoformat(last_alert_time_str)
        time_diff = datetime.now() - last_alert_time
        
        return time_diff.total_seconds() >= self.cooldown_seconds
    
    def create_alert(self, symbol, signal, price, message=None):
        """
        Create and store an alert
        
        Args:
            symbol: Stock symbol
            signal: Signal type (BUY/SELL/HOLD)
            price: Stock price at alert time
            message: Optional alert message
        
        Returns:
            bool: True if alert was created, False if cooldown active
        """
        if signal == 'HOLD':
            return False
        
        if not self.should_alert(symbol, signal):
            return False
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Insert alert
        cursor.execute('''
            INSERT INTO alerts (symbol, signal, price, message, timestamp)
            VALUES (?, ?, ?, ?, ?)
        ''', (symbol, signal, price, message, datetime.now()))
        
        # Update cooldown
        cursor.execute('''
            INSERT OR REPLACE INTO alert_cooldown (symbol, last_alert_time, last_signal)
            VALUES (?, ?, ?)
        ''', (symbol, datetime.now(), signal))
        
        conn.commit()
        conn.close()
        
        # Send email notification if enabled
        if ENABLE_EMAIL_ALERTS and ALERT_EMAIL_RECIPIENTS:
            print(f"Attempting to send email notification for {symbol} {signal} alert...")
            print(f"Recipients: {ALERT_EMAIL_RECIPIENTS}")
            try:
                self._send_email_notification(symbol, signal, price, message)
                print(f"Email notification sent successfully to {ALERT_EMAIL_RECIPIENTS}")
            except Exception as e:
                print(f"Error sending email notification: {str(e)}")
        else:
            if not ENABLE_EMAIL_ALERTS:
                print("Email alerts are disabled in config")
            elif not ALERT_EMAIL_RECIPIENTS:
                print("No email recipients configured")
        
        return True
    
    def _send_email_notification(self, symbol, signal, price, message):
        """
        Send email notification for alert
        
        Args:
            symbol: Stock symbol
            signal: Signal type
            price: Stock price
            message: Alert message
        """
        try:
            # Import here to avoid circular imports
            from flask_mail import Message
            
            # Try to get mail from app context
            try:
                from app import mail
                if not mail:
                    return
            except:
                return
            
            subject = f"Stock Alert: {signal} Signal for {symbol}"
            body = f"""
Stock Market Alert Notification

Symbol: {symbol}
Signal: {signal}
Price: ${price:.2f}
Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Details: {message or 'No additional details'}

This is an automated alert from the Stock Market Analysis System.
"""
            
            msg = Message(
                subject=subject,
                recipients=ALERT_EMAIL_RECIPIENTS,
                body=body
            )
            
            mail.send(msg)
        except ImportError:
            print("Flask-Mail not configured. Email notifications disabled.")
        except Exception as e:
            print(f"Failed to send email notification: {str(e)}")
    
    def get_recent_alerts(self, limit=50, include_acknowledged=True):
        """
        Get recent alerts
        
        Args:
            limit: Maximum number of alerts to return
            include_acknowledged: If False, exclude acknowledged alerts
        
        Returns:
            list: List of alert dictionaries
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if include_acknowledged:
            cursor.execute('''
                SELECT id, symbol, signal, price, message, timestamp, acknowledged
                FROM alerts
                ORDER BY timestamp DESC
                LIMIT ?
            ''', (limit,))
        else:
            cursor.execute('''
                SELECT id, symbol, signal, price, message, timestamp, acknowledged
                FROM alerts
                WHERE acknowledged = 0
                ORDER BY timestamp DESC
                LIMIT ?
            ''', (limit,))
        
        alerts = []
        for row in cursor.fetchall():
            alerts.append({
                'id': row[0],
                'symbol': row[1],
                'signal': row[2],
                'price': row[3],
                'message': row[4],
                'timestamp': row[5],
                'acknowledged': bool(row[6])
            })
        
        conn.close()
        return alerts
    
    def acknowledge_alert(self, alert_id):
        """
        Mark an alert as acknowledged
        
        Args:
            alert_id: Alert ID
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE alerts
            SET acknowledged = 1
            WHERE id = ?
        ''', (alert_id,))
        
        conn.commit()
        conn.close()

