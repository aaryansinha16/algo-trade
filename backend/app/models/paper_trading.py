"""
Paper Trading Models
Models for live paper trading simulation
"""

from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from enum import Enum

class OrderType(str, Enum):
    MARKET = "market"
    LIMIT = "limit"
    STOP_LOSS = "stop-loss"

class OrderSide(str, Enum):
    BUY = "buy"
    SELL = "sell"

class OrderStatus(str, Enum):
    PENDING = "pending"
    FILLED = "filled"
    PARTIAL = "partial"
    CANCELLED = "cancelled"
    REJECTED = "rejected"

class TradingStatus(str, Enum):
    STOPPED = "stopped"
    RUNNING = "running"
    PAUSED = "paused"

class Order(BaseModel):
    id: str
    session_id: str
    symbol: str
    side: OrderSide
    order_type: OrderType
    quantity: int
    price: Optional[float] = None
    filled_quantity: int = 0
    filled_price: Optional[float] = None
    status: OrderStatus = OrderStatus.PENDING
    created_at: datetime
    filled_at: Optional[datetime] = None

class Position(BaseModel):
    symbol: str
    quantity: int
    average_price: float
    current_price: float
    pnl: float
    pnl_percent: float

class TradingSession(BaseModel):
    id: str
    strategy_id: str
    strategy_name: str
    symbol: str
    initial_capital: float
    current_capital: float
    status: TradingStatus
    
    # Performance
    total_pnl: float = 0.0
    total_pnl_percent: float = 0.0
    total_trades: int = 0
    winning_trades: int = 0
    losing_trades: int = 0
    
    # Current state
    positions: List[Position] = []
    orders: List[Order] = []
    
    # Timestamps
    started_at: datetime
    stopped_at: Optional[datetime] = None
    last_update: datetime

class StartTradingRequest(BaseModel):
    strategy_id: str
    strategy_name: str
    symbol: str = "NIFTY50"
    initial_capital: float = 100000.0

class PlaceOrderRequest(BaseModel):
    session_id: str
    symbol: str
    side: OrderSide
    order_type: OrderType
    quantity: int
    price: Optional[float] = None
