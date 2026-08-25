import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.config import setting
import jwt
from jwt.exceptions import InvalidTokenError
from app.schemas.jwt import JwtFormat

def test():
    token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOjIwLCJyb2xlIjoiQURNSU4iLCJleHAiOjE3ODcyNDQ3MTUsImlhdCI6MTc4NzI0MjkxNX0.b4CcyJYS7XOrwO0WkH4Mh7D1h-eTdirmZfWG8ObqB10"
    try:
        payload = jwt.decode(
            token,
            setting.SECRET_KEY,
            algorithms=[setting.JWT_ALGORITHM]
        )
        print("Decoded Payload:", payload)
        token_data = JwtFormat(**payload)
        print("Token Data:", token_data)
    except Exception as e:
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test()
