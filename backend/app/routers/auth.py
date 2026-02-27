"""BrainyWorks – Auth Router: Register, Login, Me, Refresh"""
from fastapi import APIRouter, HTTPException, Depends, status
from datetime import datetime
import uuid
from bson import ObjectId
from app.models.schemas import UserCreate, UserLogin, UserResponse
from app.core.security import hash_password, verify_password, create_access_token, create_refresh_token, decode_token
from app.core.database import get_db
from app.core.dependencies import get_current_user

router = APIRouter()


def serialize_user(user: dict) -> dict:
    return {
        "id": str(user["_id"]),
        "email": user["email"],
        "name": user["name"],
        "role": user["role"],
        "tenant_id": user.get("tenant_id", ""),
        "is_active": user.get("is_active", True),
        "created_at": user.get("created_at", datetime.utcnow()),
    }


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(user_in: UserCreate, db=Depends(get_db)):
    """Register a new user. If no tenant_id, creates a new tenant (owner signup)."""
    existing = await db.users.find_one({"email": user_in.email})
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    tenant_id = user_in.tenant_id or str(uuid.uuid4())
    hashed = hash_password(user_in.password)

    user_doc = {
        "email": user_in.email,
        "password_hash": hashed,
        "name": user_in.name,
        "role": user_in.role,
        "tenant_id": tenant_id,
        "is_active": True,
        "created_at": datetime.utcnow(),
        "last_login": None,
    }
    result = await db.users.insert_one(user_doc)
    user_doc["_id"] = result.inserted_id

    # Create default subscription (trial)
    existing_sub = await db.subscriptions.find_one({"tenant_id": tenant_id})
    if not existing_sub:
        from datetime import timedelta
        await db.subscriptions.insert_one({
            "tenant_id": tenant_id,
            "plan": "starter",
            "price_inr": 4999,
            "status": "trial",
            "features": {"max_leads": 500, "ai_calls": 50, "campaigns": 5},
            "billing_cycle": "monthly",
            "current_period_start": datetime.utcnow(),
            "current_period_end": datetime.utcnow() + timedelta(days=14),
        })

    access_token = create_access_token({"sub": str(result.inserted_id), "tenant_id": tenant_id})
    refresh_token = create_refresh_token({"sub": str(result.inserted_id)})

    return {"access_token": access_token, "refresh_token": refresh_token, "user": serialize_user(user_doc)}


@router.post("/login")
async def login(user_in: UserLogin, db=Depends(get_db)):
    """Login with email + password, get JWT tokens."""
    user = await db.users.find_one({"email": user_in.email})
    if not user or not verify_password(user_in.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    await db.users.update_one({"_id": user["_id"]}, {"$set": {"last_login": datetime.utcnow()}})

    access_token = create_access_token({"sub": str(user["_id"]), "tenant_id": user.get("tenant_id", "")})
    refresh_token = create_refresh_token({"sub": str(user["_id"])})

    return {"access_token": access_token, "refresh_token": refresh_token, "user": serialize_user(user)}


@router.get("/me")
async def get_me(current_user=Depends(get_current_user)):
    """Get currently authenticated user profile."""
    return serialize_user(current_user)


@router.post("/refresh")
async def refresh_token(refresh_token: str, db=Depends(get_db)):
    """Use a refresh token to get a new access token."""
    payload = decode_token(refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    user_id = payload.get("sub")
    user = await db.users.find_one({"_id": ObjectId(user_id)})
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    access_token = create_access_token({"sub": str(user["_id"]), "tenant_id": user.get("tenant_id", "")})
    return {"access_token": access_token}
