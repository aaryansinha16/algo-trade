"""
User Models
Authentication and user management
"""

from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime
from enum import Enum

class UserRole(str, Enum):
    FREE = "free"
    PRO = "pro"
    ENTERPRISE = "enterprise"
    ADMIN = "admin"

class User(BaseModel):
    id: str
    email: EmailStr
    full_name: str
    role: UserRole = UserRole.FREE
    is_active: bool = True
    created_at: datetime
    updated_at: datetime
    
    # Usage tracking
    strategies_used: int = 0
    ai_generations_used: int = 0
    marketplace_publishes: int = 0
    
    # Subscription
    subscription_expires: Optional[datetime] = None

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: User

class TokenData(BaseModel):
    email: Optional[str] = None
