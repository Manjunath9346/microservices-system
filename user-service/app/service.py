from passlib.context import CryptContext
from .repository import get_user_by_email, create_user

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class UserService:
    @staticmethod
    async def register_user(email: str, password: str):
        # Check if user exists
        existing = await get_user_by_email(email)
        if existing:
            raise ValueError("User already exists")
        
        # Hash password
        hashed = pwd_context.hash(password)
        
        # Save to DB
        user = await create_user(email, hashed)
        return user