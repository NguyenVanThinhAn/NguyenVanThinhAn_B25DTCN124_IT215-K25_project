from pydantic import BaseModel
from datetime import datetime
from enum import Enum
from typing import Optional

class Priorities(str, Enum):
    LOW="LOW"
    MEDIUM="MEDIUM"
    HIGH="HIGH"

class Status(str, Enum):
    TODO="TODO"
    IN_PROGRESS="IN_PROGRESS"
    DONE="DONE"
    
class CreateActivity(BaseModel):
    title: str
    description: str
    due_date: datetime
    priority: Priorities
    status: Status
    assignee_id: Optional[int] = None
    created_at: Optional[datetime] = None

class CreateComment(BaseModel):
    content: str

class CommentResponse(BaseModel):
    id: int
    user_id: int
    content: str
    created_at: datetime
    class Config:
        from_attributes = True

class AttachmentResponse(BaseModel):
    id: int
    user_id: int
    file_name: str
    file_url: str
    created_at: datetime
    class Config:
        from_attributes = True


class UpdateActivity(BaseModel):
    title: str
    description: str
    due_date: datetime
    priority: Priorities
    status: Status

class UpdateStatusPriority(BaseModel):
    status: Status
    priority: Priorities