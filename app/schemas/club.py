from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class CreateClub(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: str
    owner_id: Optional[int] = None
    created_at: Optional[datetime] = None

class UpdateClub(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: str
    owner_id: Optional[int] = None
    updated_at: Optional[datetime] = None