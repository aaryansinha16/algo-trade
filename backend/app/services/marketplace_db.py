"""
Marketplace Database Service
Simple JSON-based storage for MVP (can be replaced with PostgreSQL later)
"""

import json
import os
from pathlib import Path
from typing import List, Optional
from datetime import datetime
import uuid

from app.models.marketplace import MarketplaceStrategy, StrategyFilter, StrategyStatus

class MarketplaceDB:
    def __init__(self, db_path: str = "data/marketplace/strategies.json"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._load_db()
    
    def _load_db(self):
        """Load strategies from JSON file"""
        if self.db_path.exists():
            with open(self.db_path, 'r') as f:
                data = json.load(f)
                self.strategies = {
                    k: MarketplaceStrategy(**v) for k, v in data.items()
                }
        else:
            self.strategies = {}
            self._save_db()
    
    def _save_db(self):
        """Save strategies to JSON file"""
        data = {
            k: v.model_dump(mode='json') for k, v in self.strategies.items()
        }
        with open(self.db_path, 'w') as f:
            json.dump(data, f, indent=2, default=str)
    
    def create_strategy(self, strategy_data: dict) -> MarketplaceStrategy:
        """Create a new strategy"""
        strategy_id = f"strat_{uuid.uuid4().hex[:12]}"
        now = datetime.now()
        
        strategy = MarketplaceStrategy(
            id=strategy_id,
            created_at=now,
            updated_at=now,
            **strategy_data
        )
        
        self.strategies[strategy_id] = strategy
        self._save_db()
        return strategy
    
    def get_strategy(self, strategy_id: str) -> Optional[MarketplaceStrategy]:
        """Get a strategy by ID"""
        return self.strategies.get(strategy_id)
    
    def update_strategy(self, strategy_id: str, updates: dict) -> Optional[MarketplaceStrategy]:
        """Update a strategy"""
        if strategy_id not in self.strategies:
            return None
        
        strategy = self.strategies[strategy_id]
        for key, value in updates.items():
            if hasattr(strategy, key):
                setattr(strategy, key, value)
        
        strategy.updated_at = datetime.now()
        self._save_db()
        return strategy
    
    def delete_strategy(self, strategy_id: str) -> bool:
        """Delete a strategy"""
        if strategy_id in self.strategies:
            del self.strategies[strategy_id]
            self._save_db()
            return True
        return False
    
    def list_strategies(self, filters: StrategyFilter) -> List[MarketplaceStrategy]:
        """List strategies with filters"""
        results = list(self.strategies.values())
        
        # Filter by status (only published)
        results = [s for s in results if s.status == StrategyStatus.PUBLISHED]
        
        # Apply filters
        if filters.strategy_type:
            results = [s for s in results if s.strategy_type == filters.strategy_type]
        
        if filters.min_return is not None:
            results = [s for s in results if s.total_return >= filters.min_return]
        
        if filters.min_sharpe is not None:
            results = [s for s in results if s.sharpe_ratio >= filters.min_sharpe]
        
        if filters.max_drawdown is not None:
            results = [s for s in results if abs(s.max_drawdown) <= abs(filters.max_drawdown)]
        
        if filters.search_query:
            query = filters.search_query.lower()
            results = [
                s for s in results 
                if query in s.name.lower() or query in s.description.lower()
            ]
        
        # Sort
        sort_key_map = {
            'likes': lambda s: s.likes,
            'views': lambda s: s.views,
            'downloads': lambda s: s.downloads,
            'return': lambda s: s.total_return,
            'sharpe': lambda s: s.sharpe_ratio,
            'recent': lambda s: s.published_at or s.created_at
        }
        
        sort_key = sort_key_map.get(filters.sort_by, lambda s: s.likes)
        results.sort(key=sort_key, reverse=True)
        
        # Pagination
        start = filters.offset
        end = start + filters.limit
        return results[start:end]
    
    def increment_views(self, strategy_id: str):
        """Increment view count"""
        if strategy_id in self.strategies:
            self.strategies[strategy_id].views += 1
            self._save_db()
    
    def increment_likes(self, strategy_id: str):
        """Increment like count"""
        if strategy_id in self.strategies:
            self.strategies[strategy_id].likes += 1
            self._save_db()
    
    def increment_downloads(self, strategy_id: str):
        """Increment download count"""
        if strategy_id in self.strategies:
            self.strategies[strategy_id].downloads += 1
            self._save_db()
    
    def increment_clones(self, strategy_id: str):
        """Increment clone count"""
        if strategy_id in self.strategies:
            self.strategies[strategy_id].clones += 1
            self._save_db()
    
    def get_leaderboard(self, metric: str = "return", limit: int = 10) -> List[MarketplaceStrategy]:
        """Get top strategies by metric"""
        results = [s for s in self.strategies.values() if s.status == StrategyStatus.PUBLISHED]
        
        metric_map = {
            'return': lambda s: s.total_return,
            'sharpe': lambda s: s.sharpe_ratio,
            'likes': lambda s: s.likes,
            'downloads': lambda s: s.downloads
        }
        
        sort_key = metric_map.get(metric, lambda s: s.total_return)
        results.sort(key=sort_key, reverse=True)
        
        return results[:limit]

# Global instance
marketplace_db = MarketplaceDB()
