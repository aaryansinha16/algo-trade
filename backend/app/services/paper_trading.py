"""
Paper Trading Service
Simulates live trading with paper money
"""

import uuid
import random
from datetime import datetime
from typing import Dict, Optional
from pathlib import Path
import json
import pandas as pd

from app.models.paper_trading import (
    TradingSession, Order, Position, OrderStatus, OrderSide, 
    TradingStatus, StartTradingRequest, PlaceOrderRequest
)

class PaperTradingService:
    def __init__(self):
        self.sessions: Dict[str, TradingSession] = {}
        self.market_data_path = Path("data/market_data")
        self.price_cache: Dict[str, float] = {}  # Cache for base prices
        self.last_prices: Dict[str, float] = {}  # Track last simulated price for continuity
        
    def start_session(self, request: StartTradingRequest) -> TradingSession:
        """Start a new paper trading session"""
        session_id = f"session_{uuid.uuid4().hex[:12]}"
        
        session = TradingSession(
            id=session_id,
            strategy_id=request.strategy_id,
            strategy_name=request.strategy_name,
            symbol=request.symbol,
            initial_capital=request.initial_capital,
            current_capital=request.initial_capital,
            status=TradingStatus.RUNNING,
            started_at=datetime.now(),
            last_update=datetime.now()
        )
        
        self.sessions[session_id] = session
        return session
    
    def get_session(self, session_id: str) -> Optional[TradingSession]:
        """Get a trading session"""
        return self.sessions.get(session_id)
    
    def stop_session(self, session_id: str) -> Optional[TradingSession]:
        """Stop a trading session"""
        session = self.sessions.get(session_id)
        if session:
            session.status = TradingStatus.STOPPED
            session.stopped_at = datetime.now()
            session.last_update = datetime.now()
        return session
    
    def pause_session(self, session_id: str) -> Optional[TradingSession]:
        """Pause a trading session"""
        session = self.sessions.get(session_id)
        if session:
            session.status = TradingStatus.PAUSED
            session.last_update = datetime.now()
        return session
    
    def resume_session(self, session_id: str) -> Optional[TradingSession]:
        """Resume a paused session"""
        session = self.sessions.get(session_id)
        if session:
            session.status = TradingStatus.RUNNING
            session.last_update = datetime.now()
        return session
    
    def get_current_price(self, symbol: str) -> float:
        """Get current market price with realistic intraday simulation"""
        # Load base price from market data (cache it)
        if symbol not in self.price_cache:
            data_file = self.market_data_path / f"{symbol.lower()}_daily.csv"
            
            if data_file.exists():
                df = pd.read_csv(data_file)
                if len(df) > 0:
                    self.price_cache[symbol] = float(df.iloc[-1]['price'])
                    print(f"Loaded base price for {symbol}: ₹{self.price_cache[symbol]}")
                else:
                    self.price_cache[symbol] = 25000.0  # Default NIFTY price
            else:
                self.price_cache[symbol] = 25000.0
        
        base_price = self.price_cache[symbol]
        
        # Get last simulated price for continuity
        if symbol not in self.last_prices:
            self.last_prices[symbol] = base_price
        
        last_price = self.last_prices[symbol]
        
        # Calculate volatility (use 0.5% default if can't calculate)
        data_file = self.market_data_path / f"{symbol.lower()}_daily.csv"
        daily_volatility = 0.005  # Default 0.5%
        
        if data_file.exists():
            df = pd.read_csv(data_file)
            if len(df) >= 2:
                latest = float(df.iloc[-1]['price'])
                prev = float(df.iloc[-2]['price'])
                daily_volatility = abs(latest - prev) / prev
        
        # Simulate intraday movement (smaller steps for continuity)
        # Use 10% of daily volatility per tick for smoother movement
        intraday_vol = daily_volatility * 0.1
        
        # Random walk from last price
        variation = random.gauss(0, intraday_vol)
        new_price = last_price * (1 + variation)
        
        # Keep price within ±3% of base price
        max_deviation = base_price * 0.03
        new_price = max(base_price - max_deviation, 
                       min(base_price + max_deviation, new_price))
        
        # Update last price
        self.last_prices[symbol] = new_price
        
        return round(new_price, 2)
    
    def place_order(self, request: PlaceOrderRequest) -> Order:
        """Place an order"""
        session = self.sessions.get(request.session_id)
        if not session:
            raise ValueError("Session not found")
        
        if session.status != TradingStatus.RUNNING:
            raise ValueError("Session is not running")
        
        order_id = f"order_{uuid.uuid4().hex[:12]}"
        current_price = self.get_current_price(request.symbol)
        
        # For market orders, fill immediately
        if request.order_type.value == "market":
            order = Order(
                id=order_id,
                session_id=request.session_id,
                symbol=request.symbol,
                side=request.side,
                order_type=request.order_type,
                quantity=request.quantity,
                price=current_price,
                filled_quantity=request.quantity,
                filled_price=current_price,
                status=OrderStatus.FILLED,
                created_at=datetime.now(),
                filled_at=datetime.now()
            )
            
            # Update session
            self._execute_order(session, order)
        else:
            # For limit orders, keep pending
            order = Order(
                id=order_id,
                session_id=request.session_id,
                symbol=request.symbol,
                side=request.side,
                order_type=request.order_type,
                quantity=request.quantity,
                price=request.price,
                status=OrderStatus.PENDING,
                created_at=datetime.now()
            )
            session.orders.append(order)
        
        session.last_update = datetime.now()
        return order
    
    def _execute_order(self, session: TradingSession, order: Order):
        """Execute a filled order and update positions"""
        # Find existing position
        position = next((p for p in session.positions if p.symbol == order.symbol), None)
        
        if order.side == OrderSide.BUY:
            # Deduct capital
            cost = order.filled_quantity * order.filled_price
            session.current_capital -= cost
            
            if position:
                # Update existing position
                total_qty = position.quantity + order.filled_quantity
                total_cost = (position.quantity * position.average_price) + cost
                position.quantity = total_qty
                position.average_price = total_cost / total_qty
            else:
                # Create new position
                position = Position(
                    symbol=order.symbol,
                    quantity=order.filled_quantity,
                    average_price=order.filled_price,
                    current_price=order.filled_price,
                    pnl=0.0,
                    pnl_percent=0.0
                )
                session.positions.append(position)
        
        elif order.side == OrderSide.SELL:
            if position and position.quantity >= order.filled_quantity:
                # Calculate P&L
                pnl = (order.filled_price - position.average_price) * order.filled_quantity
                session.total_pnl += pnl
                
                # Update capital
                proceeds = order.filled_quantity * order.filled_price
                session.current_capital += proceeds
                
                # Update position
                position.quantity -= order.filled_quantity
                
                # Remove position if fully closed
                if position.quantity == 0:
                    session.positions.remove(position)
                
                # Update trade stats
                session.total_trades += 1
                if pnl > 0:
                    session.winning_trades += 1
                else:
                    session.losing_trades += 1
        
        # Update total P&L percentage
        session.total_pnl_percent = (session.total_pnl / session.initial_capital) * 100
        
        # Add order to session
        session.orders.append(order)
    
    def update_positions(self, session_id: str):
        """Update position P&L with current market prices"""
        session = self.sessions.get(session_id)
        if not session:
            return
        
        for position in session.positions:
            current_price = self.get_current_price(position.symbol)
            position.current_price = current_price
            position.pnl = (current_price - position.average_price) * position.quantity
            position.pnl_percent = ((current_price - position.average_price) / position.average_price) * 100
        
        session.last_update = datetime.now()
    
    def get_all_sessions(self) -> list[TradingSession]:
        """Get all trading sessions"""
        return list(self.sessions.values())

# Global instance
paper_trading_service = PaperTradingService()
