"""
Configuration file for Stock Market Analysis System
"""
import os
from dotenv import load_dotenv

load_dotenv()

# Database Configuration
DATABASE_PATH = 'stock_market.db'

# API Configuration
API_TIMEOUT = 10
UPDATE_INTERVAL = 60  # seconds

# Technical Indicator Parameters
SMA_SHORT_PERIOD = 20
SMA_LONG_PERIOD = 50
EMA_SHORT_PERIOD = 12
EMA_LONG_PERIOD = 26
RSI_PERIOD = 14
MACD_SIGNAL_PERIOD = 9
BOLLINGER_PERIOD = 20
BOLLINGER_STD = 2

# Alert Rules
RSI_OVERSOLD = 30
RSI_OVERBOUGHT = 70
ALERT_COOLDOWN = 300  # 5 minutes in seconds

# Flask Configuration
SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
DEBUG = True
HOST = '0.0.0.0'
PORT = 5000

# Email Configuration (for notifications)
MAIL_SERVER = os.getenv('MAIL_SERVER', 'smtp.gmail.com')
MAIL_PORT = int(os.getenv('MAIL_PORT', 587))
MAIL_USE_TLS = os.getenv('MAIL_USE_TLS', 'True').lower() == 'true'
MAIL_USERNAME = os.getenv('MAIL_USERNAME', '')
MAIL_PASSWORD = os.getenv('MAIL_PASSWORD', '')
MAIL_DEFAULT_SENDER = os.getenv('MAIL_DEFAULT_SENDER', 'noreply@stockmarket.com')
ALERT_EMAIL_RECIPIENTS = [email.strip() for email in os.getenv('ALERT_EMAIL_RECIPIENTS', '').split(',') if email.strip()] if os.getenv('ALERT_EMAIL_RECIPIENTS') else []
ENABLE_EMAIL_ALERTS = os.getenv('ENABLE_EMAIL_ALERTS', 'False').lower() == 'true'

