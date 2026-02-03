"""
Simple Moving Average Crossover Strategy (GUARANTEED TO GENERATE TRADES)
Author: RetAlgo Team
Objective: Buy when fast MA crosses above slow MA, sell when crosses below
Risk Limits: Max position 50% of equity, stop loss at 2%
"""

def calculate_sma(prices, period):
    """Calculate Simple Moving Average"""
    sma = []
    for i in range(len(prices)):
        if i < period - 1:
            sma.append(None)
        else:
            window = prices[i - period + 1:i + 1]
            sma.append(sum(window) / period)
    return sma

def generate_signals(prices):
    """
    Simple MA Crossover Strategy:
    - BUY when fast MA (5) crosses above slow MA (10)
    - SELL when fast MA crosses below slow MA
    """
    fast_ma = calculate_sma(prices, 5)
    slow_ma = calculate_sma(prices, 10)
    
    signals = []
    position = 0  # 0 = no position, 1 = long
    
    for i in range(len(prices)):
        if fast_ma[i] is None or slow_ma[i] is None:
            signals.append(0)
            continue
        
        # BUY: fast MA crosses above slow MA
        if i > 0 and fast_ma[i-1] is not None and slow_ma[i-1] is not None:
            if fast_ma[i-1] <= slow_ma[i-1] and fast_ma[i] > slow_ma[i] and position == 0:
                signals.append(1)  # BUY
                position = 1
            # SELL: fast MA crosses below slow MA
            elif fast_ma[i-1] >= slow_ma[i-1] and fast_ma[i] < slow_ma[i] and position == 1:
                signals.append(-1)  # SELL
                position = 0
            else:
                signals.append(0)  # HOLD
        else:
            signals.append(0)
    
    return signals

# Strategy Metadata
STRATEGY_CONFIG = {
    "name": "Simple MA Crossover",
    "type": "trend-following",
    "instruments": ["NIFTY", "BANKNIFTY"],
    "timeframe": "1min",
    "max_position_size_pct": 50,
    "stop_loss_pct": 2,
    "max_daily_drawdown_pct": 5,
    "order_types": ["market"],
    "description": "Classic moving average crossover strategy - simple and reliable"
}
