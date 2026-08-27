from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import SessionLocal
from ..models.user import User, SavedChat
from ..schemas.user import UserCreate, UserRead, UserReadWithTexts, SavedChatCreate
from passlib.context import CryptContext

router = APIRouter()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/saveChat")
def save_chat(request: SavedChatCreate, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.username == request.username).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    saved_chat = SavedChat(
        title=request.title,
        input_text=request.input_text,
        output_text=request.output_text,
        mode=request.mode,
        style=request.style,
        weight=request.weight,
        user_id=db_user.id
    )
    db.add(saved_chat)
    try:
        db.commit()
        db.refresh(saved_chat)
        return {"id": saved_chat.id, "title": saved_chat.title}
    except Exception:
        db.rollback()
        raise HTTPException(status_code=400, detail="Error saving chat")

@router.post("/getUserInfo", response_model=UserReadWithTexts)
def get_user_info(user: UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.username == user.username).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    return db_user    

@router.post("/getUserInfo", response_model=UserReadWithTexts)
def get_user(user: UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.username == user.username).first()
    if not user or not pwd_context.verify(user.password, db_user.hashed_password):
        raise HTTPException(status_code=404, detail="Invalid username or password")
    return db_user    

@router.post("/login")
def login(user: UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.username == user.username).first()
    if not db_user or not pwd_context.verify(user.password, db_user.hashed_password):
        raise HTTPException(status_code=400, detail="Invalid username or password")
    return True

@router.post("/register", response_model=UserRead)
def register(user: UserCreate, db: Session = Depends(get_db)):
    hashed_pw = pwd_context.hash(user.password)
    db_user = User(username=user.username, hashed_password=hashed_pw)
    db.add(db_user)
    try:
        db.commit()
        db.refresh(db_user)
    except Exception:
        db.rollback()
        raise HTTPException(status_code=400, detail="Username already registered")
    return db_user