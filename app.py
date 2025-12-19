"""
Flask Web Application - Main application file
"""
from flask import Flask, render_template, jsonify, request
from data_fetcher import StockDataFetcher
from technical_indicators import TechnicalIndicators
from decision_engine import DecisionEngine
from alert_system import AlertSystem
from database import Database
import config

app = Flask(__name__)
app.config['SECRET_KEY'] = config.SECRET_KEY

# Email configuration (optional)
try:
    from flask_mail import Mail
    app.config['MAIL_SERVER'] = config.MAIL_SERVER
    app.config['MAIL_PORT'] = config.MAIL_PORT
    app.config['MAIL_USE_TLS'] = config.MAIL_USE_TLS
    app.config['MAIL_USERNAME'] = config.MAIL_USERNAME
    app.config['MAIL_PASSWORD'] = config.MAIL_PASSWORD
    app.config['MAIL_DEFAULT_SENDER'] = config.MAIL_DEFAULT_SENDER
    mail = Mail(app)
except ImportError:
    mail = None
    print("Flask-Mail not available. Email notifications will be disabled.")

# Initialize components
data_fetcher = StockDataFetcher()
decision_engine = DecisionEngine(config)
alert_system = AlertSystem()
database = Database()

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html')

@app.route('/api/stock/<symbol>')
def get_stock_data(symbol):
    """Get stock data and analysis for a symbol"""
    try:
        # Fetch stock data
        data = data_fetcher.get_stock_data(symbol.upper(), period='3mo', interval='1d')
        
        if data.empty:
            return jsonify({'error': f'No data available for {symbol}'}), 404
        
        # Get current price
        current_price = data['Close'].iloc[-1]
        
        # Calculate indicators
        indicators = TechnicalIndicators.calculate_all_indicators(data, config)
        
        # Generate signal
        signal_data = decision_engine.generate_signal(data, indicators, current_price)
        
        # Save to database
        database.save_stock_data(symbol.upper(), data)
        database.save_analysis(
            symbol.upper(), 
            current_price, 
            signal_data['signal'],
            signal_data['indicators']
        )
        
        # Create alert if needed
        if signal_data['signal'] in ['BUY', 'SELL']:
            message = f"{signal_data['signal']} signal for {symbol.upper()}. " + "; ".join(signal_data['reasons'][:3])
            alert_created = alert_system.create_alert(symbol.upper(), signal_data['signal'], current_price, message)
            if alert_created:
                print(f"Alert created for {symbol.upper()}: {signal_data['signal']} at ${current_price:.2f}")
            else:
                print(f"Alert not created for {symbol.upper()} (cooldown active or HOLD signal)")
        else:
            print(f"No alert for {symbol.upper()}: Signal is {signal_data['signal']}")
        
        # Prepare chart data
        chart_data = prepare_chart_data(data, indicators)
        
        # Get stock info
        stock_info = data_fetcher.get_stock_info(symbol.upper())
        
        return jsonify({
            'symbol': symbol.upper(),
            'stock_info': stock_info,
            'current_price': float(current_price),
            'signal': signal_data['signal'],
            'buy_score': signal_data['buy_score'],
            'sell_score': signal_data['sell_score'],
            'reasons': signal_data['reasons'],
            'indicators': signal_data['indicators'],
            'chart_data': chart_data
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/alerts')
def get_alerts():
    """Get recent alerts (excluding acknowledged ones for home page)"""
    limit = request.args.get('limit', 50, type=int)
    include_acknowledged = request.args.get('include_acknowledged', 'false').lower() == 'true'
    alerts = alert_system.get_recent_alerts(limit, include_acknowledged=include_acknowledged)
    return jsonify({'alerts': alerts})

@app.route('/api/alerts/<int:alert_id>/acknowledge', methods=['POST'])
def acknowledge_alert(alert_id):
    """Acknowledge an alert"""
    alert_system.acknowledge_alert(alert_id)
    return jsonify({'success': True})

@app.route('/alerts')
def alerts_history():
    """Alert history page"""
    return render_template('alerts_history.html')

@app.route('/api/alerts/all')
def get_all_alerts():
    """Get all alerts for history page (including acknowledged)"""
    limit = request.args.get('limit', 100, type=int)
    symbol = request.args.get('symbol', None)
    include_acknowledged = request.args.get('include_acknowledged', 'true').lower() == 'true'
    
    alerts = alert_system.get_recent_alerts(limit=limit * 2, include_acknowledged=include_acknowledged)
    
    # Filter by symbol if provided
    if symbol:
        alerts = [a for a in alerts if a['symbol'].upper() == symbol.upper()]
    
    return jsonify({'alerts': alerts[:limit]})

@app.route('/api/top-stocks')
def get_top_stocks():
    """Get top performing stocks"""
    category = request.args.get('category', 'gainers')  # gainers, losers, active
    limit = request.args.get('limit', 10, type=int)
    
    try:
        stocks = data_fetcher.get_top_stocks(category, limit)
        return jsonify({'stocks': stocks})
    except Exception as e:
        return jsonify({'error': str(e), 'stocks': []}), 500

@app.route('/api/popular-stocks')
def get_popular_stocks():
    """Get popular stocks list"""
    try:
        stocks = data_fetcher.get_popular_stocks()
        return jsonify({'stocks': stocks})
    except Exception as e:
        return jsonify({'error': str(e), 'stocks': []}), 500

@app.route('/api/search')
def search_stocks():
    """Search for stocks"""
    query = request.args.get('q', '')
    try:
        results = data_fetcher.search_stocks(query)
        return jsonify({'results': results})
    except Exception as e:
        return jsonify({'error': str(e), 'results': []}), 500

def prepare_chart_data(data, indicators):
    """Prepare data for chart visualization"""
    dates = [d.strftime('%Y-%m-%d') for d in data.index]
    
    chart_data = {
        'dates': dates,
        'prices': {
            'open': data['Open'].tolist(),
            'high': data['High'].tolist(),
            'low': data['Low'].tolist(),
            'close': data['Close'].tolist(),
            'volume': data['Volume'].tolist()
        },
        'indicators': {
            'sma_short': indicators['sma_short'].fillna(0).tolist(),
            'sma_long': indicators['sma_long'].fillna(0).tolist(),
            'ema_short': indicators['ema_short'].fillna(0).tolist(),
            'ema_long': indicators['ema_long'].fillna(0).tolist(),
            'rsi': indicators['rsi'].fillna(50).tolist(),
            'macd': indicators['macd']['macd'].fillna(0).tolist(),
            'macd_signal': indicators['macd']['signal'].fillna(0).tolist(),
            'macd_histogram': indicators['macd']['histogram'].fillna(0).tolist(),
            'bb_upper': indicators['bollinger']['upper'].fillna(0).tolist(),
            'bb_middle': indicators['bollinger']['middle'].fillna(0).tolist(),
            'bb_lower': indicators['bollinger']['lower'].fillna(0).tolist()
        }
    }
    
    return chart_data

if __name__ == '__main__':
    app.run(host=config.HOST, port=config.PORT, debug=config.DEBUG)

