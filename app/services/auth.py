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
    payload_dict = {
        "sub":str(payload.sub),
        "role":payload.role,
        "type": "access",
        "exp": payload.exp,
        "iat": payload.iat
    }
    if not payload_dict["exp"]:
        payload_dict["exp"] = datetime.now(timezone.utc) + timedelta(minutes=setting.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)

    payload_dict["iat"] = datetime.now(timezone.utc)
    token = jwt.encode(payload_dict,setting.SECRET_KEY,algorithm=setting.JWT_ALGORITHM)

    return token

def create_refresh_token(payload: JwtFormat):
    payload_dict = {
        "sub":str(payload.sub),
        "role":payload.role,
        "type": "refresh",
        "exp": datetime.now(timezone.utc) + timedelta(days=setting.JWT_REFRESH_TOKEN_EXPIRE_DAYS),
        "iat": datetime.now(timezone.utc)
    }
    return jwt.encode(payload_dict,setting.SECRET_KEY,algorithm=setting.JWT_ALGORITHM)

def check_valid_password(password: str,hashed_password: str):
    return bcrypt.checkpw(
        password.encode("utf-8"),
        hashed_password.encode("utf-8")
    )