import pandas as pd
import numpy as np

# Strategy Configuration
STRATEGY_CONFIG = {
    'name': 'Mean Reversion with Bollinger Bands',
    'type': 'mean_reversion',
    'risk_level': 'high',
    'instrument': 'NIFTY50',
    'timeframe': 'daily',
    'lookback_period': 20,
    'num_std_dev': 2,
    'position_size': 0.1,  # 10% of portfolio per trade
    'stop_loss_pct': 0.02  # 2% stop loss
}

def calculate_bollinger_bands(prices, window, num_std_dev):
    """Calculate Bollinger Bands."""
    rolling_mean = prices.rolling(window=window).mean()
    rolling_std = prices.rolling(window=window).std()
    
    upper_band = rolling_mean + (rolling_std * num_std_dev)
    lower_band = rolling_mean - (rolling_std * num_std_dev)
    
    return upper_band, lower_band

def generate_signals(prices):
    """Generate trading signals based on Bollinger Bands."""
    # Calculate Bollinger Bands
    upper_band, lower_band = calculate_bollinger_bands(prices['Close'], 
                                                        STRATEGY_CONFIG['lookback_period'], 
                                                        STRATEGY_CONFIG['num_std_dev'])

    signals = []
    
    for i in range(len(prices)):
        if prices['Close'].iloc[i] < lower_band.iloc[i]:  # Price is below lower band -> Buy
            signals.append(1)
        elif prices['Close'].iloc[i] > upper_band.iloc[i]:  # Price is above upper band -> Sell
            signals.append(-1)
        else:  # Price is within bands -> Hold
            signals.append(0)

    return signals

def position_size(portfolio_value, price):
    """Calculate position size based on portfolio value and risk parameters."""
    return portfolio_value * STRATEGY_CONFIG['position_size'] / price

def stop_loss(price):
    """Calculate stop loss price based on entry price and risk parameters."""
    return price * (1 - STRATEGY_CONFIG['stop_loss_pct'])

# Example usage
if __name__ == "__main__":
    # Load your data here
    # For example purposes, we will create a dummy DataFrame
    dates = pd.date_range(start='2023-01-01', periods=100)
    prices = pd.DataFrame({
        'Date': dates,
        'Close': np.random.uniform(low=10000, high=12000, size=len(dates))
    })
    prices.set_index('Date', inplace=True)

    # Generate signals
    signals = generate_signals(prices)

    # Output signals
    print(signals)  # Signals will be a list of 1 (buy), -1 (sell), 0 (hold) based on Bollinger Bands.