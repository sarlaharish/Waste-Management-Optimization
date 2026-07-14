from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.database import get_db, User
from app.schemas import LoginRequest, LoginResponse, UserCreate, UserResponse

router = APIRouter()

@router.post("/login", response_model=LoginResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> dict[str, object]:
    user = db.query(User).filter_by(username=payload.username).first()
    if not user:
        raise HTTPException(status_code=401, detail="Unknown user")

    if user.password != payload.password:
        raise HTTPException(status_code=401, detail="Invalid password")

    return {
        "access_token": f"demo-{user.role}-token",
        "token_type": "bearer",
        "user": user,
    }

@router.post("/signup", response_model=LoginResponse)
def signup(payload: UserCreate, db: Session = Depends(get_db)) -> dict[str, object]:
    existing_user = db.query(User).filter_by(username=payload.username).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already registered")

    new_user = User(
        username=payload.username,
        password=payload.password,
        name=payload.name,
        role=payload.role,
        mobile=payload.mobile,
        region=payload.region,
        points=1240 if payload.role == "citizen" else 0  # seed initial points for citizen demo
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
        "access_token": f"demo-{new_user.role}-token",
        "token_type": "bearer",
        "user": new_user,
    }

@router.get("/drivers", response_model=list[UserResponse])
def get_drivers(db: Session = Depends(get_db)) -> list[User]:
    drivers = db.query(User).filter_by(role="driver").all()
    return drivers

