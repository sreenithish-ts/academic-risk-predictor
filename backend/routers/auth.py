from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
import models, schemas
from auth import verify_password, create_access_token, hash_password, get_current_user

router = APIRouter(prefix="/api/auth", tags=["Auth"])

@router.post("/login", response_model=schemas.TokenResponse)
def login(req: schemas.LoginRequest, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == req.email).first()
    if not user or not verify_password(req.password, user.password):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    token = create_access_token({"sub": str(user.id), "role": user.role})
    return {"access_token": token, "token_type": "bearer",
            "role": user.role, "name": user.name, "user_id": user.id}

@router.post("/register", response_model=schemas.UserOut)
def register(req: schemas.UserCreate, db: Session = Depends(get_db)):
    if db.query(models.User).filter_by(email=req.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    user = models.User(name=req.name, email=req.email,
                       password=hash_password(req.password),
                       role=req.role, department=req.department)
    db.add(user); db.commit(); db.refresh(user)
    return user

@router.get("/me", response_model=schemas.UserOut)
def me(current_user: models.User = Depends(get_current_user)):
    return current_user
