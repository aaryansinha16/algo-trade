"""
Marketplace API
Browse, publish, and clone trading strategies
"""

from fastapi import APIRouter, HTTPException, Query, Depends, status
from typing import List, Optional
from datetime import datetime

from app.models.marketplace import (
    MarketplaceStrategy, 
    PublishStrategyRequest, 
    StrategyFilter,
    StrategyType,
    StrategyStatus
)
from app.services.marketplace_db import marketplace_db
from app.services.auth import auth_service

router = APIRouter()

@router.get('/strategies', response_model=List[MarketplaceStrategy])
async def list_strategies(
    strategy_type: Optional[StrategyType] = None,
    min_return: Optional[float] = None,
    min_sharpe: Optional[float] = None,
    search: Optional[str] = None,
    sort_by: str = Query("likes", regex="^(likes|views|downloads|return|sharpe|recent)$"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0)
):
    """
    List all published strategies with optional filters
    
    - **strategy_type**: Filter by strategy type
    - **min_return**: Minimum return percentage
    - **min_sharpe**: Minimum Sharpe ratio
    - **search**: Search in name and description
    - **sort_by**: Sort by likes, views, downloads, return, sharpe, or recent
    - **limit**: Number of results (max 100)
    - **offset**: Pagination offset
    """
    filters = StrategyFilter(
        strategy_type=strategy_type,
        min_return=min_return,
        min_sharpe=min_sharpe,
        search_query=search,
        sort_by=sort_by,
        limit=limit,
        offset=offset
    )
    
    return marketplace_db.list_strategies(filters)

@router.get('/strategies/{strategy_id}', response_model=MarketplaceStrategy)
async def get_strategy(strategy_id: str):
    """Get a specific strategy by ID"""
    strategy = marketplace_db.get_strategy(strategy_id)
    
    if not strategy:
        raise HTTPException(status_code=404, detail="Strategy not found")
    
    # Increment view count
    marketplace_db.increment_views(strategy_id)
    
    return strategy

@router.post('/strategies/publish', response_model=MarketplaceStrategy)
async def publish_strategy(request: PublishStrategyRequest, current_user = Depends(auth_service.get_current_user)):
    """
    Publish a new strategy to the marketplace
    
    Requires:
    - Strategy name and description
    - Working Python code
    - Author information
    - Performance metrics (optional but recommended)
    """
    
    # Check usage limit
    if not auth_service.check_usage_limit(current_user, "marketplace_publishes"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "error": "Usage limit exceeded",
                "message": f"You've reached your limit of marketplace publishes on the {current_user.role.upper()} plan.",
                "current_usage": current_user.marketplace_publishes,
                "upgrade_required": True
            }
        )
    strategy_data = request.model_dump()
    strategy_data['status'] = StrategyStatus.PUBLISHED
    strategy_data['published_at'] = datetime.now()
    
    # Set default values for missing metrics
    if strategy_data.get('total_return') is None:
        strategy_data['total_return'] = 0.0
    if strategy_data.get('sharpe_ratio') is None:
        strategy_data['sharpe_ratio'] = 0.0
    if strategy_data.get('max_drawdown') is None:
        strategy_data['max_drawdown'] = 0.0
    if strategy_data.get('win_rate') is None:
        strategy_data['win_rate'] = 0.0
    if strategy_data.get('total_trades') is None:
        strategy_data['total_trades'] = 0
    
    strategy = marketplace_db.create_strategy(strategy_data)
    
    # Increment usage counter
    auth_service.increment_usage(current_user.id, "marketplace_publishes")
    
    return strategy

@router.post('/strategies/{strategy_id}/like')
async def like_strategy(strategy_id: str):
    """Like a strategy"""
    strategy = marketplace_db.get_strategy(strategy_id)
    
    if not strategy:
        raise HTTPException(status_code=404, detail="Strategy not found")
    
    marketplace_db.increment_likes(strategy_id)
    
    return {"message": "Strategy liked", "likes": strategy.likes + 1}

@router.post('/strategies/{strategy_id}/download')
async def download_strategy(strategy_id: str):
    """Download a strategy (increments download count)"""
    strategy = marketplace_db.get_strategy(strategy_id)
    
    if not strategy:
        raise HTTPException(status_code=404, detail="Strategy not found")
    
    marketplace_db.increment_downloads(strategy_id)
    
    return {
        "code": strategy.code,
        "name": strategy.name,
        "downloads": strategy.downloads + 1
    }

@router.post('/strategies/{strategy_id}/clone')
async def clone_strategy(strategy_id: str):
    """Clone a strategy (increments clone count)"""
    strategy = marketplace_db.get_strategy(strategy_id)
    
    if not strategy:
        raise HTTPException(status_code=404, detail="Strategy not found")
    
    marketplace_db.increment_clones(strategy_id)
    
    return {
        "code": strategy.code,
        "name": f"{strategy.name} (Clone)",
        "original_id": strategy_id,
        "clones": strategy.clones + 1
    }

@router.get('/leaderboard', response_model=List[MarketplaceStrategy])
async def get_leaderboard(
    metric: str = Query("return", regex="^(return|sharpe|likes|downloads)$"),
    limit: int = Query(10, ge=1, le=50)
):
    """
    Get top performing strategies
    
    - **metric**: Rank by return, sharpe, likes, or downloads
    - **limit**: Number of results (max 50)
    """
    return marketplace_db.get_leaderboard(metric=metric, limit=limit)

@router.get('/stats')
async def get_marketplace_stats():
    """Get marketplace statistics"""
    all_strategies = list(marketplace_db.strategies.values())
    published = [s for s in all_strategies if s.status == StrategyStatus.PUBLISHED]
    
    return {
        "total_strategies": len(published),
        "total_views": sum(s.views for s in published),
        "total_likes": sum(s.likes for s in published),
        "total_downloads": sum(s.downloads for s in published),
        "avg_return": sum(s.total_return for s in published) / len(published) if published else 0,
        "top_strategy": max(published, key=lambda s: s.likes).name if published else None
    }
