"""
Mean Reversion Strategy with Bollinger Bands
Author: RetAlgo Team
Objective: Buy when price touches lower Bollinger Band, sell at upper band
Risk Limits: Max position 40% of equity, stop loss at 3%, max daily drawdown 7%
Instruments: NIFTY50, BANKNIFTY
Timeframe: 5-minute bars
"""

import numpy as np

def calculate_bollinger_bands(prices, window=20, num_std=2):
    """
    Calculate Bollinger Bands
    - Middle Band: Simple Moving Average
    - Upper Band: SMA + (std * num_std)
    - Lower Band: SMA - (std * num_std)
    """
    sma = []
    upper_band = []
    lower_band = []
    
    for i in range(len(prices)):
        if i < window:
            sma.append(None)
            upper_band.append(None)
            lower_band.append(None)
        else:
            window_prices = prices[i-window:i]
            mean = sum(window_prices) / window
            variance = sum((x - mean) ** 2 for x in window_prices) / window
            std = variance ** 0.5
            
            sma.append(mean)
            upper_band.append(mean + (std * num_std))
            lower_band.append(mean - (std * num_std))
    
    return sma, upper_band, lower_band

def generate_signals(prices):
    """
    Mean Reversion Strategy Logic:
    - BUY when price crosses below lower Bollinger Band (oversold)
    - SELL when price crosses above upper Bollinger Band (overbought)
    - HOLD in between bands
    """
    signals = []
    sma, upper_band, lower_band = calculate_bollinger_bands(prices, window=20, num_std=2)
    
    position = 0  # 0 = no position, 1 = long
    
    for i in range(len(prices)):
        if sma[i] is None:
            signals.append(0)  # Not enough data
            continue
        
        current_price = prices[i]
        
        # Buy signal: price below lower band and no position
        if current_price < lower_band[i] and position == 0:
            signals.append(1)  # BUY
            position = 1
        # Sell signal: price above upper band and have position
        elif current_price > upper_band[i] and position == 1:
            signals.append(-1)  # SELL
            position = 0
        else:
            signals.append(0)  # HOLD
    
    return signals

# Strategy Metadata (SEBI Compliance)
STRATEGY_CONFIG = {
    "name": "Bollinger Band Mean Reversion",
    "type": "mean-reversion",
    "author": "RetAlgo Team",
    "version": "1.0.0",
    "instruments": ["NIFTY50", "BANKNIFTY"],
    "timeframe": "5min",
    "max_position_size_pct": 40,
    "stop_loss_pct": 3,
    "max_daily_drawdown_pct": 7,
    "order_types": ["limit", "market"],
    "risk_parameters": {
        "bollinger_window": 20,
        "bollinger_std": 2,
        "max_trades_per_day": 5,
        "min_profit_target_pct": 1.5
    },
    "description": "Statistical arbitrage strategy using Bollinger Bands to identify mean reversion opportunities"
}

# Backtest Configuration
BACKTEST_CONFIG = {
    "initial_capital": 500000,
    "commission_pct": 0.05,
    "slippage_pct": 0.02,
    "leverage": 1.0
}
