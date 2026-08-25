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
    assignee_id: int
    created_at: Optional[datetime] | None = None


class UpdateActivity(BaseModel):
    title: str
    description: str
    due_date: datetime
    priority: Priorities
    status: Status

class UpdateStatusPriority(BaseModel):
    status: Status
    priority: Priorities