"""
Volatility Breakout Strategy with Volume Confirmation
Author: RetAlgo Team
Objective: Capture breakout moves using support/resistance levels with volume confirmation
Risk Limits: Max position 50% of equity, stop loss at 2%, max daily drawdown 5%
Instruments: NIFTY, BANKNIFTY, FINNIFTY
Timeframe: 30-minute bars
"""

def find_support_resistance(prices, window=20):
    """
    Identify support and resistance levels
    Support = recent local minimum
    Resistance = recent local maximum
    """
    support_levels = []
    resistance_levels = []
    
    for i in range(len(prices)):
        if i < window:
            support_levels.append(min(prices[:i+1]) if i > 0 else prices[0])
            resistance_levels.append(max(prices[:i+1]) if i > 0 else prices[0])
        else:
            window_prices = prices[i-window:i]
            support_levels.append(min(window_prices))
            resistance_levels.append(max(window_prices))
    
    return support_levels, resistance_levels

def calculate_atr(prices, period=14):
    """
    Calculate Average True Range (ATR) for volatility measurement
    Simplified version using price ranges
    """
    atr_values = []
    
    for i in range(len(prices)):
        if i < period:
            atr_values.append(0)
            continue
        
        ranges = []
        for j in range(i - period + 1, i + 1):
            if j > 0:
                true_range = abs(prices[j] - prices[j-1])
                ranges.append(true_range)
        
        atr = sum(ranges) / len(ranges) if ranges else 0
        atr_values.append(atr)
    
    return atr_values

def generate_signals(prices):
    """
    Breakout Strategy Logic:
    - BUY when price breaks above resistance with high volatility (ATR)
    - SELL when price breaks below support or profit target hit
    - Volume confirmation (simulated by price momentum)
    """
    signals = []
    support, resistance = find_support_resistance(prices, window=20)
    atr = calculate_atr(prices, period=14)
    
    position = 0  # 0 = no position, 1 = long
    entry_price = 0
    
    for i in range(len(prices)):
        if i < 20:
            signals.append(0)
            continue
        
        current_price = prices[i]
        current_resistance = resistance[i-1]  # Previous resistance
        current_support = support[i-1]  # Previous support
        current_atr = atr[i]
        
        # Calculate momentum (volume proxy)
        momentum = abs(current_price - prices[i-1]) if i > 0 else 0
        high_volume = momentum > (current_atr * 0.5) if current_atr > 0 else False
        
        # BUY: Breakout above resistance with volume
        if (current_price > current_resistance and 
            high_volume and 
            position == 0):
            signals.append(1)  # BUY
            position = 1
            entry_price = current_price
        
        # SELL: Break below support OR profit target (3% gain)
        elif position == 1:
            profit_pct = ((current_price - entry_price) / entry_price * 100) if entry_price > 0 else 0
            
            if current_price < current_support or profit_pct >= 3.0:
                signals.append(-1)  # SELL
                position = 0
                entry_price = 0
            else:
                signals.append(0)  # HOLD
        else:
            signals.append(0)  # HOLD
    
    return signals

# Strategy Metadata (SEBI Compliance)
STRATEGY_CONFIG = {
    "name": "Volatility Breakout with Volume Confirmation",
    "type": "breakout",
    "author": "RetAlgo Team",
    "version": "1.5.0",
    "instruments": ["NIFTY", "BANKNIFTY", "FINNIFTY"],
    "timeframe": "30min",
    "max_position_size_pct": 50,
    "stop_loss_pct": 2.0,
    "max_daily_drawdown_pct": 5,
    "order_types": ["stop-limit", "market"],
    "risk_parameters": {
        "support_resistance_window": 20,
        "atr_period": 14,
        "breakout_confirmation_multiplier": 1.5,
        "profit_target_pct": 3.0,
        "max_trades_per_day": 4,
        "min_atr_threshold": 0.5
    },
    "description": "Captures strong directional moves by identifying breakouts from consolidation ranges with volume confirmation",
    "entry_conditions": [
        "Price breaks above resistance level",
        "High volume confirmation (momentum > 0.5 * ATR)",
        "No existing position"
    ],
    "exit_conditions": [
        "Price breaks below support level",
        "Profit target of 3% reached",
        "End of trading session"
    ],
    "edge_cases": [
        "False breakouts in ranging markets",
        "Gap openings may skip entry levels",
        "Low liquidity during breakout may cause slippage"
    ],
    "recommendations": [
        "Use in trending market conditions",
        "Avoid during major news events",
        "Monitor ATR for volatility regime changes"
    ]
}

# Backtest Configuration
BACKTEST_CONFIG = {
    "initial_capital": 750000,
    "commission_pct": 0.04,
    "slippage_pct": 0.03,
    "leverage": 1.0,
    "position_sizing": "fixed_percentage",
    "rebalance_frequency": "daily"
}
