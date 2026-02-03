"""
Authentication Service
JWT token generation, password hashing, user management
"""

from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
import bcrypt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
import os
import uuid
import json
from pathlib import Path

from app.models.user import User, UserCreate, UserRole, TokenData

# Configuration
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production-please-make-it-very-long-and-random")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # 7 days

# OAuth2 scheme
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

class AuthService:
    def __init__(self):
        self.users_db_path = Path("data/users/users.json")
        self.users_db_path.parent.mkdir(parents=True, exist_ok=True)
        self._load_users()
    
    def _load_users(self):
        """Load users from JSON file"""
        if self.users_db_path.exists():
            with open(self.users_db_path, 'r') as f:
                data = json.load(f)
                self.users = {k: User(**v) for k, v in data.items()}
        else:
            self.users = {}
            self._save_users()
    
    def _save_users(self):
        """Save users to JSON file"""
        data = {k: v.model_dump(mode='json') for k, v in self.users.items()}
        with open(self.users_db_path, 'w') as f:
            json.dump(data, f, indent=2, default=str)
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify a password against its hash"""
        password_bytes = plain_password.encode('utf-8')
        return bcrypt.checkpw(password_bytes, hashed_password.encode('utf-8'))
    
    def get_password_hash(self, password: str) -> str:
        """Hash a password"""
        password_bytes = password.encode('utf-8')
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password_bytes, salt)
        return hashed.decode('utf-8')
    
    def get_user_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        for user in self.users.values():
            if user.email == email:
                return user
        return None
    
    def get_user_by_id(self, user_id: str) -> Optional[User]:
        """Get user by ID"""
        return self.users.get(user_id)
    
    def create_user(self, user_create: UserCreate) -> User:
        """Create a new user"""
        # Check if user already exists
        if self.get_user_by_email(user_create.email):
            raise ValueError("Email already registered")
        
        # Create user
        user_id = f"user_{uuid.uuid4().hex[:12]}"
        now = datetime.now()
        
        user = User(
            id=user_id,
            email=user_create.email,
            full_name=user_create.full_name,
            role=UserRole.FREE,
            is_active=True,
            created_at=now,
            updated_at=now
        )
        
        # Store hashed password separately (not in User model)
        self.users[user_id] = user
        
        # Store password hash in separate file
        passwords_path = Path("data/users/passwords.json")
        if passwords_path.exists():
            with open(passwords_path, 'r') as f:
                passwords = json.load(f)
        else:
            passwords = {}
        
        passwords[user_id] = self.get_password_hash(user_create.password)
        
        with open(passwords_path, 'w') as f:
            json.dump(passwords, f, indent=2)
        
        self._save_users()
        return user
    
    def authenticate_user(self, email: str, password: str) -> Optional[User]:
        """Authenticate a user"""
        user = self.get_user_by_email(email)
        if not user:
            return None
        
        # Load password hash
        passwords_path = Path("data/users/passwords.json")
        if not passwords_path.exists():
            return None
        
        with open(passwords_path, 'r') as f:
            passwords = json.load(f)
        
        hashed_password = passwords.get(user.id)
        if not hashed_password:
            return None
        
        if not self.verify_password(password, hashed_password):
            return None
        
        return user
    
    def create_access_token(self, data: dict, expires_delta: Optional[timedelta] = None) -> str:
        """Create JWT access token"""
        to_encode = data.copy()
        
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        return encoded_jwt
    
    def decode_token(self, token: str) -> TokenData:
        """Decode JWT token"""
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            email: str = payload.get("sub")
            if email is None:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Could not validate credentials"
                )
            return TokenData(email=email)
        except JWTError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials"
            )
    
    async def get_current_user(self, token: str = Depends(oauth2_scheme)) -> User:
        """Get current user from token"""
        token_data = self.decode_token(token)
        user = self.get_user_by_email(token_data.email)
        
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found"
            )
        
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Inactive user"
            )
        
        return user
    
    def increment_usage(self, user_id: str, metric: str):
        """Increment usage counter for a user"""
        user = self.get_user_by_id(user_id)
        if user:
            if metric == "strategies":
                user.strategies_used += 1
            elif metric == "ai_generations":
                user.ai_generations_used += 1
            elif metric == "marketplace_publishes":
                user.marketplace_publishes += 1
            
            user.updated_at = datetime.now()
            self._save_users()
    
    def check_usage_limit(self, user: User, metric: str) -> bool:
        """Check if user has exceeded usage limit"""
        limits = {
            UserRole.FREE: {
                "strategies": 5,
                "ai_generations": 5,
                "marketplace_publishes": 1
            },
            UserRole.PRO: {
                "strategies": float('inf'),
                "ai_generations": float('inf'),
                "marketplace_publishes": float('inf')
            },
            UserRole.ENTERPRISE: {
                "strategies": float('inf'),
                "ai_generations": float('inf'),
                "marketplace_publishes": float('inf')
            }
        }
        
        role_limits = limits.get(user.role, limits[UserRole.FREE])
        
        if metric == "strategies":
            return user.strategies_used < role_limits["strategies"]
        elif metric == "ai_generations":
            return user.ai_generations_used < role_limits["ai_generations"]
        elif metric == "marketplace_publishes":
            return user.marketplace_publishes < role_limits["marketplace_publishes"]
        
        return True

# Global instance
auth_service = AuthService()
