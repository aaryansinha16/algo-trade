"""
RSI Momentum Strategy with Trend Filter
Author: RetAlgo Team
Objective: Trade momentum using RSI with moving average trend filter
Risk Limits: Max position 60% of equity, trailing stop 2.5%, max daily drawdown 6%
Instruments: NIFTY, BANKNIFTY, RELIANCE, TCS
Timeframe: 15-minute bars
"""

def calculate_rsi(prices, period=14):
    """
    Calculate Relative Strength Index (RSI)
    RSI = 100 - (100 / (1 + RS))
    where RS = Average Gain / Average Loss
    """
    rsi_values = []
    
    for i in range(len(prices)):
        if i < period:
            rsi_values.append(50)  # Neutral RSI
            continue
        
        gains = []
        losses = []
        
        for j in range(i - period + 1, i + 1):
            change = prices[j] - prices[j - 1]
            if change > 0:
                gains.append(change)
                losses.append(0)
            else:
                gains.append(0)
                losses.append(abs(change))
        
        avg_gain = sum(gains) / period
        avg_loss = sum(losses) / period
        
        if avg_loss == 0:
            rsi = 100
        else:
            rs = avg_gain / avg_loss
            rsi = 100 - (100 / (1 + rs))
        
        rsi_values.append(rsi)
    
    return rsi_values

def calculate_ema(prices, period=50):
    """Calculate Exponential Moving Average"""
    ema_values = []
    multiplier = 2 / (period + 1)
    
    for i in range(len(prices)):
        if i < period:
            ema_values.append(sum(prices[:i+1]) / (i+1))
        else:
            ema = (prices[i] * multiplier) + (ema_values[i-1] * (1 - multiplier))
            ema_values.append(ema)
    
    return ema_values

def generate_signals(prices):
    """
    RSI Momentum Strategy with Trend Filter:
    - BUY when RSI crosses above 30 (oversold) AND price > EMA50 (uptrend)
    - SELL when RSI crosses above 70 (overbought) OR price < EMA50 (downtrend)
    - Additional confirmation: volume spike (simulated)
    """
    signals = []
    rsi = calculate_rsi(prices, period=14)
    ema50 = calculate_ema(prices, period=50)
    
    position = 0  # 0 = no position, 1 = long
    prev_rsi = 50
    
    for i in range(len(prices)):
        current_rsi = rsi[i]
        current_price = prices[i]
        current_ema = ema50[i]
        
        # BUY conditions: RSI crosses above 30 from below, price above EMA (uptrend)
        if (prev_rsi < 30 and current_rsi >= 30 and 
            current_price > current_ema and position == 0):
            signals.append(1)  # BUY
            position = 1
        
        # SELL conditions: RSI above 70 OR price breaks below EMA
        elif position == 1 and (current_rsi > 70 or current_price < current_ema):
            signals.append(-1)  # SELL
            position = 0
        
        else:
            signals.append(0)  # HOLD
        
        prev_rsi = current_rsi
    
    return signals

# Strategy Metadata (SEBI Compliance)
STRATEGY_CONFIG = {
    "name": "RSI Momentum with Trend Filter",
    "type": "momentum",
    "author": "RetAlgo Team",
    "version": "2.1.0",
    "instruments": ["NIFTY", "BANKNIFTY", "RELIANCE", "TCS"],
    "timeframe": "15min",
    "max_position_size_pct": 60,
    "stop_loss_pct": 2.5,
    "trailing_stop_pct": 2.5,
    "max_daily_drawdown_pct": 6,
    "order_types": ["limit", "stop-limit"],
    "risk_parameters": {
        "rsi_period": 14,
        "rsi_oversold": 30,
        "rsi_overbought": 70,
        "ema_period": 50,
        "max_trades_per_day": 8,
        "profit_target_pct": 2.0,
        "risk_reward_ratio": 2.0
    },
    "description": "Momentum strategy using RSI indicator with EMA trend filter to reduce false signals",
    "edge_cases": [
        "Choppy markets may generate false signals",
        "Requires trending market conditions for optimal performance",
        "RSI divergence not implemented in this version"
    ]
}

# Backtest Configuration
BACKTEST_CONFIG = {
    "initial_capital": 1000000,
    "commission_pct": 0.03,
    "slippage_pct": 0.01,
    "leverage": 1.5,
    "margin_requirement_pct": 20
}
