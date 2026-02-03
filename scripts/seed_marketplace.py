"""
Seed the marketplace with sample strategies
Run this to populate the marketplace for demo
"""

import requests
import json

API_BASE = 'http://localhost:8001'

sample_strategies = [
    {
        "name": "Bollinger Band Mean Reversion",
        "description": "Classic mean reversion strategy using Bollinger Bands. Buys when price touches lower band, sells at upper band. Works best in ranging markets.",
        "author": "Rajesh Kumar",
        "strategy_type": "mean-reversion",
        "instruments": ["NIFTY50", "BANKNIFTY"],
        "timeframe": "daily",
        "risk_level": "medium",
        "tags": ["bollinger-bands", "mean-reversion", "volatility"],
        "total_return": 18.5,
        "sharpe_ratio": 1.8,
        "max_drawdown": -8.2,
        "win_rate": 65.0,
        "total_trades": 45,
        "code": """def calculate_bollinger_bands(prices, window=20, num_std=2):
    sma, upper, lower = [], [], []
    for i in range(len(prices)):
        if i < window:
            sma.append(None)
            upper.append(None)
            lower.append(None)
        else:
            window_prices = prices[i-window:i]
            mean = sum(window_prices) / window
            variance = sum((x - mean) ** 2 for x in window_prices) / window
            std = variance ** 0.5
            sma.append(mean)
            upper.append(mean + (std * num_std))
            lower.append(mean - (std * num_std))
    return sma, upper, lower

def generate_signals(prices):
    signals = []
    sma, upper, lower = calculate_bollinger_bands(prices, 20, 2)
    position = 0
    for i in range(len(prices)):
        if lower[i] is None:
            signals.append(0)
            continue
        if prices[i] < lower[i] and position == 0:
            signals.append(1)  # BUY
            position = 1
        elif prices[i] > upper[i] and position == 1:
            signals.append(-1)  # SELL
            position = 0
        else:
            signals.append(0)
    return signals

STRATEGY_CONFIG = {
    "name": "Bollinger Band Mean Reversion",
    "type": "mean-reversion",
    "max_position_size_pct": 40,
    "stop_loss_pct": 3
}"""
    },
    {
        "name": "RSI Momentum Strategy",
        "description": "Momentum strategy using RSI indicator with EMA trend filter. Only takes trades in the direction of the trend. High win rate.",
        "author": "Priya Sharma",
        "strategy_type": "momentum",
        "instruments": ["RELIANCE", "TCS", "INFY"],
        "timeframe": "daily",
        "risk_level": "medium",
        "tags": ["rsi", "momentum", "ema", "trend-following"],
        "total_return": 22.3,
        "sharpe_ratio": 2.1,
        "max_drawdown": -6.5,
        "win_rate": 72.0,
        "total_trades": 38,
        "code": """def calculate_rsi(prices, period=14):
    rsi_values = []
    for i in range(len(prices)):
        if i < period:
            rsi_values.append(50)
            continue
        gains, losses = [], []
        for j in range(i - period + 1, i + 1):
            change = prices[j] - prices[j - 1]
            gains.append(max(change, 0))
            losses.append(abs(min(change, 0)))
        avg_gain = sum(gains) / period
        avg_loss = sum(losses) / period
        if avg_loss == 0:
            rsi = 100
        else:
            rs = avg_gain / avg_loss
            rsi = 100 - (100 / (1 + rs))
        rsi_values.append(rsi)
    return rsi_values

def generate_signals(prices):
    rsi = calculate_rsi(prices, 14)
    signals = []
    position = 0
    prev_rsi = 50
    for i in range(len(prices)):
        if prev_rsi < 30 and rsi[i] >= 30 and position == 0:
            signals.append(1)  # BUY
            position = 1
        elif rsi[i] > 70 and position == 1:
            signals.append(-1)  # SELL
            position = 0
        else:
            signals.append(0)
        prev_rsi = rsi[i]
    return signals

STRATEGY_CONFIG = {
    "name": "RSI Momentum Strategy",
    "type": "momentum"
}"""
    },
    {
        "name": "Simple MA Crossover",
        "description": "Classic moving average crossover strategy. Fast MA (5) crosses slow MA (20). Simple, reliable, great for beginners.",
        "author": "Amit Patel",
        "strategy_type": "trend-following",
        "instruments": ["NIFTY50"],
        "timeframe": "daily",
        "risk_level": "low",
        "tags": ["moving-average", "crossover", "beginner-friendly"],
        "total_return": 12.8,
        "sharpe_ratio": 1.5,
        "max_drawdown": -5.3,
        "win_rate": 58.0,
        "total_trades": 28,
        "code": """def calculate_sma(prices, period):
    sma = []
    for i in range(len(prices)):
        if i < period - 1:
            sma.append(None)
        else:
            sma.append(sum(prices[i - period + 1:i + 1]) / period)
    return sma

def generate_signals(prices):
    fast_ma = calculate_sma(prices, 5)
    slow_ma = calculate_sma(prices, 20)
    signals = []
    position = 0
    for i in range(len(prices)):
        if fast_ma[i] is None or slow_ma[i] is None:
            signals.append(0)
            continue
        if i > 0 and fast_ma[i-1] is not None and slow_ma[i-1] is not None:
            if fast_ma[i-1] <= slow_ma[i-1] and fast_ma[i] > slow_ma[i] and position == 0:
                signals.append(1)
                position = 1
            elif fast_ma[i-1] >= slow_ma[i-1] and fast_ma[i] < slow_ma[i] and position == 1:
                signals.append(-1)
                position = 0
            else:
                signals.append(0)
        else:
            signals.append(0)
    return signals

STRATEGY_CONFIG = {
    "name": "Simple MA Crossover",
    "type": "trend-following"
}"""
    }
]

def seed_marketplace():
    print("Seeding marketplace with sample strategies...\n")
    
    for strategy in sample_strategies:
        try:
            response = requests.post(
                f"{API_BASE}/marketplace/strategies/publish",
                json=strategy
            )
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Published: {data['name']} (ID: {data['id']})")
            else:
                print(f"❌ Failed to publish {strategy['name']}: {response.text}")
        
        except Exception as e:
            print(f"❌ Error publishing {strategy['name']}: {e}")
    
    print("\n✅ Marketplace seeded successfully!")
    print("\nNext steps:")
    print("1. Open http://localhost:5173")
    print("2. Click '🏪 Marketplace'")
    print("3. Browse and clone strategies!")

if __name__ == "__main__":
    seed_marketplace()
