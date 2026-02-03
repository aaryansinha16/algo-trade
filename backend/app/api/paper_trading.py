"""
Paper Trading API
Live paper trading with simulated broker
"""

from fastapi import APIRouter, HTTPException
from typing import List

from app.models.paper_trading import (
    TradingSession, StartTradingRequest, PlaceOrderRequest, 
    Order, OrderSide, OrderType
)
from app.services.paper_trading import paper_trading_service

router = APIRouter()

@router.post('/sessions/start', response_model=TradingSession)
async def start_trading_session(request: StartTradingRequest):
    """
    Start a new paper trading session
    
    - **strategy_id**: ID of the strategy to trade
    - **strategy_name**: Name of the strategy
    - **symbol**: Trading symbol (NIFTY50, BANKNIFTY, etc.)
    - **initial_capital**: Starting capital in INR
    """
    try:
        session = paper_trading_service.start_session(request)
        return session
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get('/sessions/{session_id}', response_model=TradingSession)
async def get_trading_session(session_id: str):
    """Get a trading session by ID"""
    session = paper_trading_service.get_session(session_id)
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Update positions with current prices
    paper_trading_service.update_positions(session_id)
    
    return session

@router.get('/sessions', response_model=List[TradingSession])
async def list_trading_sessions():
    """List all trading sessions"""
    return paper_trading_service.get_all_sessions()

@router.post('/sessions/{session_id}/stop', response_model=TradingSession)
async def stop_trading_session(session_id: str):
    """Stop a trading session"""
    session = paper_trading_service.stop_session(session_id)
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return session

@router.post('/sessions/{session_id}/pause', response_model=TradingSession)
async def pause_trading_session(session_id: str):
    """Pause a trading session"""
    session = paper_trading_service.pause_session(session_id)
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return session

@router.post('/sessions/{session_id}/resume', response_model=TradingSession)
async def resume_trading_session(session_id: str):
    """Resume a paused trading session"""
    session = paper_trading_service.resume_session(session_id)
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return session

@router.post('/orders/place', response_model=Order)
async def place_order(request: PlaceOrderRequest):
    """
    Place an order
    
    - **session_id**: Trading session ID
    - **symbol**: Trading symbol
    - **side**: BUY or SELL
    - **order_type**: MARKET, LIMIT, or STOP_LOSS
    - **quantity**: Number of shares
    - **price**: Limit price (for limit orders)
    """
    try:
        order = paper_trading_service.place_order(request)
        return order
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get('/market/price/{symbol}')
async def get_market_price(symbol: str):
    """Get current market price for a symbol"""
    try:
        price = paper_trading_service.get_current_price(symbol)
        return {"symbol": symbol, "price": price}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post('/sessions/{session_id}/execute-signal')
async def execute_signal(session_id: str, signal: int, symbol: str):
    """
    Execute a trading signal
    
    - **signal**: 1 for BUY, -1 for SELL, 0 for HOLD
    - **symbol**: Trading symbol
    """
    session = paper_trading_service.get_session(session_id)
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    if signal == 0:
        return {"message": "HOLD signal, no action taken"}
    
    # Get current price
    current_price = paper_trading_service.get_current_price(symbol)
    
    # Calculate quantity based on available capital
    if signal == 1:  # BUY
        # Use 90% of available capital
        available = session.current_capital * 0.9
        quantity = int(available // current_price)
        
        if quantity > 0:
            order_request = PlaceOrderRequest(
                session_id=session_id,
                symbol=symbol,
                side=OrderSide.BUY,
                order_type=OrderType.MARKET,
                quantity=quantity
            )
            order = paper_trading_service.place_order(order_request)
            return {"message": "BUY order executed", "order": order}
        else:
            return {"message": "Insufficient capital for BUY"}
    
    elif signal == -1:  # SELL
        # Find position
        position = next((p for p in session.positions if p.symbol == symbol), None)
        
        if position and position.quantity > 0:
            order_request = PlaceOrderRequest(
                session_id=session_id,
                symbol=symbol,
                side=OrderSide.SELL,
                order_type=OrderType.MARKET,
                quantity=position.quantity
            )
            order = paper_trading_service.place_order(order_request)
            return {"message": "SELL order executed", "order": order}
        else:
            return {"message": "No position to SELL"}
    
    return {"message": "Invalid signal"}
