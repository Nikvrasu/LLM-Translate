from typing import Optional
from pydantic import BaseModel, Field

class AssistRequest(BaseModel):
    original_text: str
    mode: str
    weight: float
    style: str
    username: Optional[str] = None
    password: Optional[str] = None