from sqlalchemy import Column, Integer, String, Text, Float, DateTime, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)

    saved_chats = relationship("SavedChat", back_populates="user")

class SavedChat(Base):
    __tablename__ = "saved_chats"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, default="Chat")
    input_text = Column(Text)
    output_text = Column(Text)
    mode = Column(String)  # "full" or "grammar"
    style = Column(String, default="neutral")
    weight = Column(Float, default=0.8)
    created_at = Column(DateTime, default=datetime.utcnow)
    user_id = Column(Integer, ForeignKey("users.id"))
    
    user = relationship("User", back_populates="saved_chats")

