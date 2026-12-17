from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.db import get_db
from app.models import User
from app.schemas import RegisterRequest, LoginRequest, TokenOut, UserOut
from app.security import hash_password, verify_password, create_token
from app.config import settings
from app.dependencies import current_user

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=TokenOut, status_code=201)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    email = payload.email.lower()
    if db.query(User).filter(func.lower(User.email) == email).first():
        raise HTTPException(status_code=409, detail="An account with this email already exists")
    user = User(email=email, full_name=payload.full_name.strip(),
                password_hash=hash_password(payload.password),
                education_level=payload.education_level, role="student")
    db.add(user)
    db.commit()
    db.refresh(user)
    token = create_token(str(user.id), "access", timedelta(minutes=settings.access_token_minutes))
    return TokenOut(access_token=token, expires_in=settings.access_token_minutes * 60, user=user)

@router.post("/login", response_model=TokenOut)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(func.lower(User.email) == payload.email.lower()).first()
    if not user or not verify_password(payload.password, user.password_hash) or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password")
    token = create_token(str(user.id), "access", timedelta(minutes=settings.access_token_minutes))
    return TokenOut(access_token=token, expires_in=settings.access_token_minutes * 60, user=user)

@router.get("/me", response_model=UserOut)
def me(user: User = Depends(current_user)):
    return user
