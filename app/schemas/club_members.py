from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class CreateMemberClub(BaseModel):
    user_id: int
    role: str = "MEMBER"
    joined_at: datetime | None = None