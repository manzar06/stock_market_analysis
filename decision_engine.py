"""
Rule-Based Decision Engine - Generates buy/sell/hold signals based on technical indicators
"""
import pandas as pd

class DecisionEngine:
    """Generates trading signals based on technical analysis rules"""
    
    def __init__(self, config):
        self.config = config
    
    def generate_signal(self, data, indicators, current_price):
        """
        Generate buy/sell/hold signal based on technical indicators
        
        Args:
            data: pandas DataFrame with OHLCV data
            indicators: dict with calculated indicators
            current_price: Current stock price
        
        Returns:
            dict with signal ('BUY', 'SELL', 'HOLD') and reasoning
        """
        close = data['Close']
        latest_idx = len(close) - 1
        
        # Get latest indicator values
        rsi = indicators['rsi'].iloc[latest_idx] if not indicators['rsi'].isna().iloc[latest_idx] else 50
        sma_short = indicators['sma_short'].iloc[latest_idx] if not indicators['sma_short'].isna().iloc[latest_idx] else current_price
        sma_long = indicators['sma_long'].iloc[latest_idx] if not indicators['sma_long'].isna().iloc[latest_idx] else current_price
        macd = indicators['macd']['macd'].iloc[latest_idx] if not indicators['macd']['macd'].isna().iloc[latest_idx] else 0
        macd_signal = indicators['macd']['signal'].iloc[latest_idx] if not indicators['macd']['signal'].isna().iloc[latest_idx] else 0
        bb_upper = indicators['bollinger']['upper'].iloc[latest_idx] if not indicators['bollinger']['upper'].isna().iloc[latest_idx] else current_price * 1.1
        bb_lower = indicators['bollinger']['lower'].iloc[latest_idx] if not indicators['bollinger']['lower'].isna().iloc[latest_idx] else current_price * 0.9
        support = indicators['support_resistance']['support']
        resistance = indicators['support_resistance']['resistance']
        
        reasons = []
        buy_score = 0
        sell_score = 0
        
        # Rule 1: RSI Analysis
        if rsi < self.config.RSI_OVERSOLD:
            buy_score += 2
            reasons.append(f"RSI is oversold ({rsi:.2f} < {self.config.RSI_OVERSOLD})")
        elif rsi > self.config.RSI_OVERBOUGHT:
            sell_score += 2
            reasons.append(f"RSI is overbought ({rsi:.2f} > {self.config.RSI_OVERBOUGHT})")
        
        # Rule 2: Moving Average Crossover
        if sma_short > sma_long:
            buy_score += 1
            reasons.append("Short-term MA above long-term MA (bullish)")
        else:
            sell_score += 1
            reasons.append("Short-term MA below long-term MA (bearish)")
        
        # Rule 3: Price vs Moving Averages
        if current_price > sma_short and current_price > sma_long:
            buy_score += 1
            reasons.append("Price above both MAs")
        elif current_price < sma_short and current_price < sma_long:
            sell_score += 1
            reasons.append("Price below both MAs")
        
        # Rule 4: MACD Signal
        if macd > macd_signal:
            buy_score += 1
            reasons.append("MACD above signal line")
        else:
            sell_score += 1
            reasons.append("MACD below signal line")
        
        # Rule 5: Bollinger Bands
        if current_price < bb_lower:
            buy_score += 1
            reasons.append("Price below lower Bollinger Band (oversold)")
        elif current_price > bb_upper:
            sell_score += 1
            reasons.append("Price above upper Bollinger Band (overbought)")
        
        # Rule 6: Support and Resistance
        if current_price > support and current_price < support * 1.02:
            buy_score += 1
            reasons.append("Price near support level")
        elif current_price < resistance and current_price > resistance * 0.98:
            sell_score += 1
            reasons.append("Price near resistance level")
        
        # Generate final signal
        if buy_score > sell_score and buy_score >= 3:
            signal = 'BUY'
        elif sell_score > buy_score and sell_score >= 3:
            signal = 'SELL'
        else:
            signal = 'HOLD'
        
        return {
            'signal': signal,
            'buy_score': buy_score,
            'sell_score': sell_score,
            'reasons': reasons,
            'indicators': {
                'rsi': round(rsi, 2),
                'sma_short': round(sma_short, 2),
                'sma_long': round(sma_long, 2),
                'macd': round(macd, 4),
                'macd_signal': round(macd_signal, 4),
                'bb_upper': round(bb_upper, 2),
                'bb_lower': round(bb_lower, 2),
                'support': round(support, 2),
                'resistance': round(resistance, 2)
            }
        }

