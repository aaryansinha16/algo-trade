STRATEGY_CONFIG = {
    'name': 'Moving Average Crossover Strategy',
    'type': 'trend-following',
    'instrument': 'NIFTY50',
    'timeframe': 'daily',
    'risk_level': 'low',
    'risk_parameters': {
        'position_size': 0.1,  # 10% of account equity
        'stop_loss_percentage': 0.02,  # 2% stop loss
    },
}

def calculate_sma(prices, period):
    """Calculate Simple Moving Average (SMA) for a given period."""
    return prices.rolling(window=period).mean()

def calculate_ema(prices, period):
    """Calculate Exponential Moving Average (EMA) for a given period."""
    return prices.ewm(span=period, adjust=False).mean()

def calculate_rsi(prices, period=14):
    """Calculate Relative Strength Index (RSI) for a given period."""
    delta = prices.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    rs = gain / loss
    return 100 - (100 / (1 + rs))

def generate_signals(prices):
    """Generate trading signals based on moving average crossover strategy."""
    
    # Calculate short-term and long-term MAs
    short_ma = calculate_sma(prices, 5)
    long_ma = calculate_sma(prices, 20)
    
    # Create a DataFrame to hold signals
    signals = [0] * len(prices)
    
    # Generate signals based on crossover logic
    for i in range(1, len(prices)):
        if short_ma[i] > long_ma[i] and short_ma[i - 1] <= long_ma[i - 1]:
            signals[i] = 1  # Buy signal
        elif short_ma[i] < long_ma[i] and short_ma[i - 1] >= long_ma[i - 1]:
            signals[i] = -1  # Sell signal
    
    return signals

def position_size(account_equity, risk_params):
    """Calculate position size based on account equity and risk parameters."""
    return account_equity * risk_params['position_size']

def apply_stop_loss(entry_price, risk_params):
    """Calculate stop loss price based on entry price and risk parameters."""
    return entry_price * (1 - risk_params['stop_loss_percentage'])

# Example usage (assuming `prices` is a pandas Series of closing prices):
# signals = generate_signals(prices)
# print(signals)  # Output the generated signals

# Note: This code assumes that prices is a pandas Series of historical closing prices for NIFTY50.