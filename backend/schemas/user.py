from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class UserCreate(BaseModel):
    username: str
    password: str

class UserRead(BaseModel):
    id: int
    username: str
    
    class Config:
        from_attributes = True


class SavedChatCreate(BaseModel):
    title: Optional[str] = "Chat"
    input_text: str
    output_text: str
    mode: str
    style: Optional[str] = "neutral"
    weight: Optional[float] = 0.8
    username: str

class SavedChatRead(BaseModel):
    id: int
    title: str
    input_text: str
    output_text: str
    mode: str
    style: str
    weight: float
    created_at: datetime
    
    class Config:
        from_attributes = True

class UserReadWithTexts(BaseModel):
    id: int
    username: str
    saved_chats: List[SavedChatRead] = []
    
    class Config:
        from_attributes = True

