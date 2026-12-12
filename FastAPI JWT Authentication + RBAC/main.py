"""
Task 2: User Authentication & RBAC with JWT (FastAPI)

Install:
    pip install fastapi uvicorn "python-jose[cryptography]" "passlib[bcrypt]" "bcrypt==4.0.1" python-multipart

Run:
    SECRET_KEY=$(openssl rand -hex 32) uvicorn main:app --reload

(bcrypt is pinned to 4.0.1 because passlib 1.7.4 breaks with newer bcrypt releases.)
"""
import os
from datetime import datetime, timedelta, timezone
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel, Field

# ---------- Config ----------
SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-change-me")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

app = FastAPI(title="Auth & RBAC Demo")

# ---------- In-memory "database" (swap for a real DB) ----------
fake_users_db: dict[str, dict] = {}


@app.on_event("startup")
def seed_admin() -> None:
    fake_users_db["admin"] = {
        "username": "admin",
        "hashed_password": pwd_context.hash(os.getenv("ADMIN_PASSWORD", "admin12345")),
        "role": "admin",
    }


# ---------- Schemas ----------
class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=8, max_length=128)


class UserOut(BaseModel):
    username: str
    role: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------- Helpers ----------
def create_access_token(username: str, role: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    claims = {"sub": username, "role": role, "exp": expire}
    return jwt.encode(claims, SECRET_KEY, algorithm=ALGORITHM)


def authenticate_user(username: str, password: str) -> dict | None:
    user = fake_users_db.get(username)
    if not user or not pwd_context.verify(password, user["hashed_password"]):
        return None
    return user


# ---------- Dependencies ----------
async def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]) -> dict:
    credentials_exc = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str | None = payload.get("sub")
        if username is None:
            raise credentials_exc
    except JWTError:
        raise credentials_exc

    user = fake_users_db.get(username)
    if user is None:
        raise credentials_exc
    return user


def require_roles(*allowed: str):
    """Dependency factory for RBAC: Depends(require_roles("admin"))."""

    async def checker(user: Annotated[dict, Depends(get_current_user)]) -> dict:
        if user["role"] not in allowed:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Insufficient permissions")
        return user

    return checker


# ---------- Routes ----------
@app.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(data: UserCreate):
    if data.username in fake_users_db:
        raise HTTPException(status.HTTP_409_CONFLICT, "Username already taken")
    # Role is always "user" here; clients must never choose their own role.
    fake_users_db[data.username] = {
        "username": data.username,
        "hashed_password": pwd_context.hash(data.password),
        "role": "user",
    }
    return UserOut(username=data.username, role="user")


@app.post("/token", response_model=Token)
def login(form: Annotated[OAuth2PasswordRequestForm, Depends()]):
    user = authenticate_user(form.username, form.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return Token(access_token=create_access_token(user["username"], user["role"]))


@app.get("/me", response_model=UserOut)
def read_me(user: Annotated[dict, Depends(get_current_user)]):
    return UserOut(username=user["username"], role=user["role"])


@app.get("/admin/users", response_model=list[UserOut])
def list_users(_: Annotated[dict, Depends(require_roles("admin"))]):
    return [UserOut(username=u["username"], role=u["role"]) for u in fake_users_db.values()]
