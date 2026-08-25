from pydantic import BaseModel
from typing import Optional

class JwtFormat(BaseModel):
    sub: str
    role: str
    type: str = "access"
    exp: Optional[int] = None
    iat: Optional[int] = None