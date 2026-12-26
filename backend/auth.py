
import os
import sqlite3
import secrets
import uuid
from pathlib import Path
from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash
from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr, Field

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "users.db"

SECRET_KEY = os.getenv("TWIGGY_SECRET_KEY")
if not SECRET_KEY:
    raise RuntimeError("TWIGGY_SECRET_KEY environment variable is required")

ALGORITHM = "HS256"
TOKEN_EXPIRE_MINUTES = 60 * 24

router = APIRouter(prefix="/api", tags=["Authentication"])
password_hash = PasswordHash.recommended()
security = HTTPBearer()


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_auth_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                address TEXT DEFAULT '',
                diet TEXT DEFAULT 'veg',
                allergens TEXT DEFAULT '',
                default_budget REAL DEFAULT 500,
                created_at TEXT NOT NULL
            )
        """)


def create_token(user_id: int):
    expires = datetime.now(timezone.utc) + timedelta(
        minutes=TOKEN_EXPIRE_MINUTES
    )
    return jwt.encode(
        {"sub": str(user_id), "exp": expires},
        SECRET_KEY,
        algorithm=ALGORITHM
    )


class RegisterRequest(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class ProfileRequest(BaseModel):
    address: str = Field(default="", max_length=300)
    diet: str = "veg"
    allergens: list[str] = Field(default_factory=list)
    default_budget: float = Field(default=500, ge=0, le=2000)


class EvalProfile(BaseModel):
    diet: str = "veg"
    allergens: list[str] = Field(default_factory=list)
    city: str = Field(min_length=1, max_length=100)
    budget: float = Field(default=500, ge=0, le=2000)


class EvalTokenRequest(BaseModel):
    profile: EvalProfile


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    try:
        payload = jwt.decode(
            credentials.credentials,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )
        user_id = int(payload["sub"])
    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    with get_db() as conn:
        user = conn.execute(
            "SELECT * FROM users WHERE id = ?", (user_id,)
        ).fetchone()

    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    return dict(user)


@router.post("/auth/register")
def register(data: RegisterRequest):
    init_auth_db()

    with get_db() as conn:
        existing = conn.execute(
            "SELECT id FROM users WHERE email = ?",
            (str(data.email).lower(),)
        ).fetchone()

        if existing:
            raise HTTPException(
                status_code=409,
                detail="Email already registered"
            )

        cursor = conn.execute("""
            INSERT INTO users (name, email, password_hash, created_at)
            VALUES (?, ?, ?, ?)
        """, (
            data.name.strip(),
            str(data.email).lower(),
            password_hash.hash(data.password),
            datetime.now(timezone.utc).isoformat()
        ))
        user_id = cursor.lastrowid

    return {
        "message": "Registration successful",
        "token": create_token(user_id)
    }


@router.post("/auth/login")
def login(data: LoginRequest):
    init_auth_db()

    with get_db() as conn:
        user = conn.execute(
            "SELECT * FROM users WHERE email = ?",
            (str(data.email).lower(),)
        ).fetchone()

    if not user or not password_hash.verify(
        data.password, user["password_hash"]
    ):
        raise HTTPException(
            status_code=401,
            detail="Incorrect email or password"
        )

    return {
        "message": "Login successful",
        "token": create_token(user["id"])
    }


# Competition-required evaluation token endpoint
@router.post("/eval/token")
def create_eval_token(data: EvalTokenRequest):
    init_auth_db()

    profile = data.profile

    if profile.diet not in ["veg", "nonveg", "jain", "eggetarian"]:
        raise HTTPException(status_code=400, detail="Invalid diet")

    email = f"eval_{uuid.uuid4().hex}@twiggy.local"
    name = "Evaluation User"
    password = secrets.token_urlsafe(24)

    with get_db() as conn:
        cursor = conn.execute("""
            INSERT INTO users
            (name, email, password_hash, address, diet,
             allergens, default_budget, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            name,
            email,
            password_hash.hash(password),
            profile.city,
            profile.diet,
            ",".join(profile.allergens),
            profile.budget,
            datetime.now(timezone.utc).isoformat()
        ))

        user_id = cursor.lastrowid

    return {"token": create_token(user_id)}


@router.get("/profile")
def get_profile(user=Depends(get_current_user)):
    return {
        "id": user["id"],
        "name": user["name"],
        "email": user["email"],
        "address": user["address"],
        "diet": user["diet"],
        "allergens": user["allergens"].split(",")
        if user["allergens"] else [],
        "default_budget": user["default_budget"]
    }


@router.put("/profile")
def update_profile(
    data: ProfileRequest,
    user=Depends(get_current_user)
):
    if data.diet not in ["veg", "nonveg", "jain", "eggetarian"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid diet preference"
        )

    with get_db() as conn:
        conn.execute("""
            UPDATE users
            SET address = ?, diet = ?, allergens = ?, default_budget = ?
            WHERE id = ?
        """, (
            data.address.strip(),
            data.diet,
            ",".join(data.allergens),
            data.default_budget,
            user["id"]
        ))

    return {"message": "Profile updated successfully"}
