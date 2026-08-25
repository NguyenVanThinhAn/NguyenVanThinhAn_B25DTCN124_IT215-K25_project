from app.core.config import setting
from datetime import datetime,timedelta,timezone
import bcrypt
import jwt
from app.schemas.jwt import JwtFormat

def hash_pass(password: str):
    encoded = password.encode("utf-8")
    hashed_password = bcrypt.hashpw(encoded,bcrypt.gensalt(setting.BCRYPT_ROUNDS))
    return hashed_password.decode("utf-8")

def create_jwt(payload: JwtFormat):
    payload = {
        "sub":str(payload.sub),
        "role":payload.role,
        "exp": payload.exp,
        "iat": payload.iat
    }
    if not payload["exp"]:
        payload["exp"] = datetime.now(timezone.utc) + timedelta(minutes=setting.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)

    payload["iat"] = datetime.now(timezone.utc)
    token = jwt.encode(payload,setting.SECRET_KEY,algorithm=setting.JWT_ALGORITHM)

    return token

def check_valid_password(password: str,hashed_password: str):
    return bcrypt.checkpw(
        password.encode("utf-8"),
        hashed_password.encode("utf-8")
    )