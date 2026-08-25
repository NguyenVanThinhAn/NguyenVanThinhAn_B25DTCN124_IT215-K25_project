from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class CreateClub(BaseModel):
    name: str
    description: str
    owner_id: Optional[int] = None
    created_at: Optional[datetime] = None

class UpdateClub(BaseModel):
    name: str
    description: str
    owner_id: Optional[int] = None
    updated_at: Optional[datetime] = None