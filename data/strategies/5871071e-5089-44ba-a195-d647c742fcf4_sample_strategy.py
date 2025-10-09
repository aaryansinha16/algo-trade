"""
Sample Moving Average Crossover Strategy
Author: Test User
Objective: Buy when price crosses above moving average, sell when below
Risk Limits: Max position size 50% of equity, stop loss at 2%
"""

def generate_signals(prices):
    """
    Simple moving average crossover strategy
    - Buy signal when current price > 5-period moving average
    - Sell signal when current price < 5-period moving average
    """
    signals = []
    window = 5
    
    for i in range(len(prices)):
        if i < window:
            signals.append(0)  # Hold, not enough data
        else:
            ma = sum(prices[i-window:i]) / window
            current_price = prices[i]
            
            if current_price > ma:
                signals.append(1)  # Buy signal
            elif current_price < ma:
                signals.append(-1)  # Sell signal
            else:
                signals.append(0)  # Hold
    
    return signals

# Strategy Metadata
STRATEGY_CONFIG = {
    "name": "MA Crossover Strategy",
    "type": "momentum",
    "instruments": ["NIFTY", "BANKNIFTY"],
    "timeframe": "1min",
    "max_position_size_pct": 50,
    "stop_loss_pct": 2,
    "max_daily_drawdown_pct": 5,
    "order_types": ["market", "limit"]
}
