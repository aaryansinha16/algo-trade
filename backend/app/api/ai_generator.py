"""
AI Strategy Generator API
Converts natural language descriptions into working strategy code
"""

from fastapi import APIRouter, HTTPException, Depends, status
from pydantic import BaseModel
from typing import Optional
import os
from app.services.auth import auth_service

router = APIRouter()

class StrategyRequest(BaseModel):
    description: str
    instrument: Optional[str] = "NIFTY50"
    timeframe: Optional[str] = "daily"
    risk_level: Optional[str] = "medium"  # low, medium, high

class StrategyResponse(BaseModel):
    code: str
    explanation: str
    strategy_name: str
    estimated_complexity: str

@router.post('/generate')
async def generate_strategy(request: StrategyRequest, current_user = Depends(auth_service.get_current_user)):
    """Generate a trading strategy using AI"""
    
    # Check usage limit
    if not auth_service.check_usage_limit(current_user, "ai_generations"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "error": "Usage limit exceeded",
                "message": f"You've reached your limit of AI generations on the {current_user.role.upper()} plan.",
                "current_usage": current_user.ai_generations_used,
                "upgrade_required": True
            }
        )
    
    from openai import OpenAI
    
    api_key = os.environ.get('OPENAI_API_KEY')
    if not api_key:
        raise HTTPException(status_code=500, detail="OpenAI API key not configured")
    
    client = OpenAI(api_key=api_key)
    
    # Create detailed prompt for strategy generation
    system_prompt = """You are an expert algorithmic trading strategy developer. 
Generate complete, working Python trading strategy code based on user descriptions.

The code must include:
1. A generate_signals(prices) function that returns a list of signals (1=buy, -1=sell, 0=hold)
2. STRATEGY_CONFIG dictionary with metadata (name, type, risk parameters, etc.)
3. Proper indicator calculations (SMA, EMA, RSI, Bollinger Bands, etc.)
4. Clear comments explaining the logic
5. Risk management (position sizing, stop loss)

The strategy should be:
- Deterministic and reproducible
- Well-commented
- Production-ready
- Following best practices

Return ONLY the Python code, no markdown formatting."""

    user_prompt = f"""Create a trading strategy with these requirements:

Description: {request.description}
Instrument: {request.instrument}
Timeframe: {request.timeframe}
Risk Level: {request.risk_level}

Generate complete Python code with:
- generate_signals(prices) function
- STRATEGY_CONFIG dictionary
- All necessary indicator calculations
- Comments explaining the logic

Make it production-ready and well-structured."""

    try:
        # Generate strategy code
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7,
            max_tokens=2000
        )
        
        generated_code = response.choices[0].message.content.strip()
        
        # Clean up markdown code blocks if present
        if generated_code.startswith('```python'):
            generated_code = generated_code.replace('```python', '').replace('```', '').strip()
        elif generated_code.startswith('```'):
            generated_code = generated_code.replace('```', '').strip()
        
        # Generate explanation
        explanation_prompt = f"""Explain this trading strategy in simple terms for a trader:

{generated_code[:1000]}

Provide:
1. What the strategy does (2-3 sentences)
2. Entry conditions
3. Exit conditions
4. Risk management approach

Keep it concise and clear."""

        explanation_response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a trading strategy explainer. Be concise and clear."},
                {"role": "user", "content": explanation_prompt}
            ],
            temperature=0.5,
            max_tokens=500
        )
        
        explanation = explanation_response.choices[0].message.content.strip()
        
        # Extract strategy name from code
        strategy_name = "AI Generated Strategy"
        if 'STRATEGY_CONFIG' in generated_code and '"name"' in generated_code:
            try:
                import re
                name_match = re.search(r'"name":\s*"([^"]+)"', generated_code)
                if name_match:
                    strategy_name = name_match.group(1)
            except:
                pass
        
        # Estimate complexity
        complexity = "Medium"
        if len(generated_code) < 500:
            complexity = "Simple"
        elif len(generated_code) > 1000:
            complexity = "Advanced"
        
        # Increment usage counter
        auth_service.increment_usage(current_user.id, "ai_generations")
        
        return StrategyResponse(
            code=generated_code,
            explanation=explanation,
            strategy_name=strategy_name,
            estimated_complexity=complexity
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate strategy: {str(e)}")

@router.post('/validate')
async def validate_strategy(code: str):
    """
    Validate generated strategy code
    Checks for required functions and proper syntax
    """
    try:
        # Basic validation
        if 'generate_signals' not in code:
            return {"valid": False, "error": "Missing generate_signals function"}
        
        if 'STRATEGY_CONFIG' not in code:
            return {"valid": False, "error": "Missing STRATEGY_CONFIG dictionary"}
        
        # Try to compile the code
        compile(code, '<string>', 'exec')
        
        return {"valid": True, "message": "Strategy code is valid"}
        
    except SyntaxError as e:
        return {"valid": False, "error": f"Syntax error: {str(e)}"}
    except Exception as e:
        return {"valid": False, "error": f"Validation error: {str(e)}"}
