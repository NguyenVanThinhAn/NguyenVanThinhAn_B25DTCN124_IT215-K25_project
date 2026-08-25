from pydantic import BaseModel

from typing import Optional,Any
from datetime import datetime


class BaseResponse(BaseModel):
    status_code: int
    message: Optional[Any]
    data: Optional[Any]
    error: Optional[Any]
    timestamp: str
    path: str

    @classmethod
    def create(cls, status_code, message, data, error, timestamp, path):
        return cls(
            status_code=status_code,
            message=message,
            data=data,
            error=error,
            timestamp=timestamp or datetime.now().isoformat(),
            path=path
        ).model_dump()