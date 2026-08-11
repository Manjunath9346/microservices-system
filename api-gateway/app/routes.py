from fastapi import APIRouter, HTTPException, Depends
from .nats_client import NATSClient
from .middleware import verify_jwt
import jwt
import os
from datetime import datetime, timedelta

router = APIRouter(prefix="/api/v1")
nats_client = NATSClient()
SECRET = os.getenv("JWT_SECRET", "your-secret")

# --- Public routes ---
@router.post("/auth/register")
async def register(email: str, password: str):
    try:
        # Send NATS request to User Service
        response = await nats_client.request(
            "user.register",
            {"email": email, "password": password},
            timeout=5
        )
        if "error" in response:
            raise HTTPException(400, response["error"])
        return response
    except TimeoutError:
        raise HTTPException(503, "User service unavailable")

@router.post("/auth/login")
async def login(email: str, password: str):
    # For simplicity, we expect User Service to validate password.
    # Here we just mock a login check via NATS (or you can call a "user.login" handler).
    # Since we only have register, we'll simulate login by checking JWT creation.
    # In production, add a "user.login" subject in User Service.
    
    # Mock check (real implementation would call NATS to verify password)
    # We'll just create a token for any valid email for demo.
    if "@" not in email:
        raise HTTPException(400, "Invalid email")
    
    # Generate JWT
    payload = {
        "sub": email,
        "exp": datetime.utcnow() + timedelta(hours=1)
    }
    token = jwt.encode(payload, SECRET, algorithm="HS256")
    return {"access_token": token, "token_type": "bearer"}

# --- Protected routes ---
@router.get("/user/profile")
async def get_profile(user_data: dict = Depends(verify_jwt)):
    # user_data contains JWT payload
    return {
        "user_id": user_data.get("sub"),
        "email": user_data.get("email", user_data.get("sub")),
        "message": "Protected data retrieved successfully"
    }
@router.get("/notification/status")
async def notification_status():

    try:

        response = await nats_client.request(
            "notification.status",
            {},
            timeout=3
        )

        return response

    except TimeoutError:

        raise HTTPException(
            status_code=503,
            detail="Notification Service unavailable"
        )