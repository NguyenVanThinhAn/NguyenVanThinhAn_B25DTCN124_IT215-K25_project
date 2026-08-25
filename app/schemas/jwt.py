from pydantic import BaseModel
from typing import Optional

class JwtFormat(BaseModel):
    sub: str
    role: str
    exp: Optional[int] = None
    iat: Optional[int] = None