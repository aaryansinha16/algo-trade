"""
Marketplace Models
Database models for strategy marketplace
"""

from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from enum import Enum

class StrategyType(str, Enum):
    MOMENTUM = "momentum"
    MEAN_REVERSION = "mean-reversion"
    BREAKOUT = "breakout"
    TREND_FOLLOWING = "trend-following"
    ARBITRAGE = "arbitrage"
    OTHER = "other"

class StrategyStatus(str, Enum):
    DRAFT = "draft"
    PUBLISHED = "published"
    FEATURED = "featured"
    ARCHIVED = "archived"

class MarketplaceStrategy(BaseModel):
    id: str
    name: str
    description: str
    code: str
    author: str
    author_email: Optional[str] = None
    strategy_type: StrategyType
    status: StrategyStatus
    
    # Performance metrics
    total_return: float = 0.0
    sharpe_ratio: float = 0.0
    max_drawdown: float = 0.0
    win_rate: float = 0.0
    total_trades: int = 0
    
    # Engagement metrics
    views: int = 0
    likes: int = 0
    downloads: int = 0
    clones: int = 0
    
    # Metadata
    instruments: List[str] = []
    timeframe: str = "daily"
    risk_level: str = "medium"
    tags: List[str] = []
    
    # Timestamps
    created_at: datetime
    updated_at: datetime
    published_at: Optional[datetime] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "strat_123",
                "name": "Bollinger Band Mean Reversion",
                "description": "A mean reversion strategy using Bollinger Bands",
                "author": "John Doe",
                "strategy_type": "mean-reversion",
                "status": "published",
                "total_return": 15.5,
                "sharpe_ratio": 1.8,
                "views": 150,
                "likes": 25,
                "downloads": 10
            }
        }

class PublishStrategyRequest(BaseModel):
    name: str
    description: str
    code: str
    author: str
    author_email: Optional[str] = None
    strategy_type: StrategyType
    instruments: List[str] = ["NIFTY50"]
    timeframe: str = "daily"
    risk_level: str = "medium"
    tags: List[str] = []
    
    # Performance metrics (from backtest)
    total_return: Optional[float] = None
    sharpe_ratio: Optional[float] = None
    max_drawdown: Optional[float] = None
    win_rate: Optional[float] = None
    total_trades: Optional[int] = None

class StrategyFilter(BaseModel):
    strategy_type: Optional[StrategyType] = None
    min_return: Optional[float] = None
    min_sharpe: Optional[float] = None
    max_drawdown: Optional[float] = None
    search_query: Optional[str] = None
    sort_by: str = "likes"  # likes, views, downloads, return, sharpe
    limit: int = 20
    offset: int = 0
