"""
Authentication API
User registration, login, profile management
"""

from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from datetime import timedelta

from app.models.user import User, UserCreate, UserLogin, Token
from app.services.auth import auth_service, ACCESS_TOKEN_EXPIRE_MINUTES

router = APIRouter()

@router.post('/register', response_model=Token)
async def register(user_create: UserCreate):
    """
    Register a new user
    
    - **email**: Valid email address
    - **password**: Minimum 8 characters
    - **full_name**: User's full name
    """
    try:
        # Validate password strength
        if len(user_create.password) < 8:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Password must be at least 8 characters"
            )
        
        if len(user_create.password) > 72:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Password must be less than 72 characters"
            )
        
        # Create user
        user = auth_service.create_user(user_create)
        
        # Create access token
        access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = auth_service.create_access_token(
            data={"sub": user.email},
            expires_delta=access_token_expires
        )
        
        return Token(access_token=access_token, user=user)
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Registration failed: {str(e)}"
        )

@router.post('/login', response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    """
    Login with email and password
    
    Returns JWT access token
    """
    user = auth_service.authenticate_user(form_data.username, form_data.password)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth_service.create_access_token(
        data={"sub": user.email},
        expires_delta=access_token_expires
    )
    
    return Token(access_token=access_token, user=user)

@router.get('/me', response_model=User)
async def get_current_user(current_user: User = Depends(auth_service.get_current_user)):
    """
    Get current logged-in user
    
    Requires authentication token
    """
    return current_user

@router.get('/usage')
async def get_usage(current_user: User = Depends(auth_service.get_current_user)):
    """
    Get current user's usage statistics
    """
    limits = {
        "free": {
            "strategies": 5,
            "ai_generations": 5,
            "marketplace_publishes": 1
        },
        "pro": {
            "strategies": "unlimited",
            "ai_generations": "unlimited",
            "marketplace_publishes": "unlimited"
        }
    }
    
    role_limits = limits.get(current_user.role, limits["free"])
    
    return {
        "user_id": current_user.id,
        "role": current_user.role,
        "usage": {
            "strategies": {
                "used": current_user.strategies_used,
                "limit": role_limits["strategies"]
            },
            "ai_generations": {
                "used": current_user.ai_generations_used,
                "limit": role_limits["ai_generations"]
            },
            "marketplace_publishes": {
                "used": current_user.marketplace_publishes,
                "limit": role_limits["marketplace_publishes"]
            }
        },
        "subscription_expires": current_user.subscription_expires
    }

@router.post('/upgrade')
async def upgrade_to_pro(current_user: User = Depends(auth_service.get_current_user)):
    """
    Upgrade user to Pro tier
    
    (In production, this would be called after successful payment)
    """
    # This is a placeholder - actual upgrade happens after payment
    return {
        "message": "Upgrade initiated",
        "redirect_url": "/payment/checkout"
    }
