import pandas as pd
from typing import Dict, Any

class SimpleBacktester:
    def __init__(self, df: pd.DataFrame, cash: float = 100000):
        self.df = df.sort_values('timestamp')
        self.cash = cash
        self.position = 0
        self.trades = []

    def run(self, signals: pd.Series) -> Dict[str, Any]:
        equity = self.cash
        for ts, signal in signals.items():
            price = float(self.df.loc[self.df['timestamp'] == ts, 'price'].iloc[0])
            if signal == 1 and self.position == 0:
                qty = int(equity // price)
                if qty <= 0:
                    print(f"Skipping BUY at {ts}: insufficient funds (equity={equity}, price={price})")
                    continue
                self.position += qty
                equity -= qty * price
                self.trades.append({'timestamp': ts, 'action': 'buy', 'price': price, 'qty': qty})
                print(f"BUY: {qty} @ {price} at {ts}")
            elif signal == -1 and self.position > 0:
                equity += self.position * price
                self.trades.append({'timestamp': ts, 'action': 'sell', 'price': price, 'qty': self.position})
                print(f"SELL: {self.position} @ {price} at {ts}")
                self.position = 0
        final_price = float(self.df.iloc[-1]['price'])
        final_equity = equity + self.position * final_price
        print(f"Backtest complete: {len(self.trades)} trades executed")
        print(f"Final equity: {final_equity} (P&L: {final_equity - self.cash})")
        return {'start_cash': self.cash, 'final_equity': final_equity, 'trades': self.trades}
