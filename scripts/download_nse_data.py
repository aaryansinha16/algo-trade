"""
Download historical data from NSE/Yahoo Finance
Run this once to populate sample market data
"""

import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
import os

# Create market data directory
os.makedirs('data/market_data', exist_ok=True)

# Indian market symbols (Yahoo Finance format)
symbols = {
    # Indices
    'NIFTY50': '^NSEI',
    'BANKNIFTY': '^NSEBANK',
    
    # Top 20 stocks by market cap
    'RELIANCE': 'RELIANCE.NS',
    'TCS': 'TCS.NS',
    'HDFCBANK': 'HDFCBANK.NS',
    'INFY': 'INFY.NS',
    'ICICIBANK': 'ICICIBANK.NS',
    'HINDUNILVR': 'HINDUNILVR.NS',
    'ITC': 'ITC.NS',
    'SBIN': 'SBIN.NS',
    'BHARTIARTL': 'BHARTIARTL.NS',
    'KOTAKBANK': 'KOTAKBANK.NS',
    'LT': 'LT.NS',
    'AXISBANK': 'AXISBANK.NS',
    'BAJFINANCE': 'BAJFINANCE.NS',
    'ASIANPAINT': 'ASIANPAINT.NS',
    'MARUTI': 'MARUTI.NS',
    'TITAN': 'TITAN.NS',
    'SUNPHARMA': 'SUNPHARMA.NS',
    'ULTRACEMCO': 'ULTRACEMCO.NS',
    'NESTLEIND': 'NESTLEIND.NS',
    'WIPRO': 'WIPRO.NS'
}

# Download 1 year of data
end_date = datetime.now()
start_date = end_date - timedelta(days=365)

print("Downloading historical data from Yahoo Finance...")
print(f"Date range: {start_date.date()} to {end_date.date()}\n")

for name, symbol in symbols.items():
    try:
        print(f"Downloading {name} ({symbol})...")
        
        # Download data
        df = yf.download(symbol, start=start_date, end=end_date, interval='1d', progress=False)
        
        if df.empty:
            print(f"  ❌ No data found for {name}")
            continue
        
        # Format for our system
        df_formatted = pd.DataFrame({
            'timestamp': df.index.strftime('%Y-%m-%dT09:15:00'),
            'price': df['Close'].values.flatten().round(2)
        })
        
        # Save to CSV
        output_file = f'data/market_data/{name.lower()}_daily.csv'
        df_formatted.to_csv(output_file, index=False)
        
        print(f"  ✅ Saved {len(df_formatted)} days to {output_file}")
        print(f"     Price range: ₹{df_formatted['price'].min():.2f} - ₹{df_formatted['price'].max():.2f}\n")
        
    except Exception as e:
        print(f"  ❌ Error downloading {name}: {e}\n")

print("\n✅ Data download complete!")
print("\nNext steps:")
print("1. Update backend to load from data/market_data/")
print("2. Add instrument selector to frontend")
print("3. Users can now backtest on real market data!")
