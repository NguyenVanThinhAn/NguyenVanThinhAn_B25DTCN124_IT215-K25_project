from fastapi import APIRouter,Depends,HTTPException,status,Request,Query
from fastapi.security import OAuth2PasswordRequestForm
from app.core.config import setting
from datetime import datetime,timedelta,timezone
import bcrypt
import jwt
from jwt.exceptions import InvalidTokenError
from app.schemas.jwt import JwtFormat

from app.db.database import get_db
from sqlalchemy.orm import Session
from app.services import user,auth
from app.schemas.__init__ import CreateUser,BaseResponse,UserLogin

from app.models.__init__ import UserModel


router = APIRouter()

@router.post("/auth/register",tags=["auth"])
def register(user_in: CreateUser ,request: Request,db: Session = Depends(get_db)):

    user_in.password_hash = auth.hash_pass(user_in.password_hash)
    add_result = user.add(db,user_in)
    payload = JwtFormat(
        sub=str(add_result.id),
        role=add_result.role
    )
    token = auth.create_jwt(payload)

    response = BaseResponse.create(
        status.HTTP_201_CREATED,
        "Đã tạo thành công người dùng mới",
        token,
        None,
        None,
        request.url.path
    )

    return response

@router.post("/auth/login",tags=["auth"])
def login(request: Request,form_data: OAuth2PasswordRequestForm = Depends(),db: Session = Depends(get_db)):
    email = form_data.username
    password = form_data.password

    user = db.query(UserModel).filter(UserModel.email == email).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email hoặc mật khẩu không đúng"
        )

    check_result = auth.check_valid_password(
        password,
        user.password_hash
    )

    if not check_result:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email hoặc mật khẩu không đúng"
        )

    payload = JwtFormat(
        sub=str(user.id),
        role=user.role
    )

    return {
        "access_token": auth.create_jwt(payload),
        "refresh_token": auth.create_refresh_token(payload),
        "token_type": "bearer"
    }

@router.post("/auth/refresh",tags=["auth"])
def refresh_token(request: Request, refresh_token: str = Query(..., description="Refresh token"), db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(
            refresh_token,
            setting.SECRET_KEY,
            algorithms=[setting.JWT_ALGORITHM]
        )
        token_data = JwtFormat(**payload)
        
        if token_data.type != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Sai loại Token. Cần Refresh Token",
            )
    except InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh Token không hợp lệ hoặc đã hết hạn",
        )

    # Lấy thông tin user hiện tại (để chắc chắn user vẫn đang active)
    current_user = db.query(UserModel).filter(UserModel.id == token_data.sub).first()
    if not current_user or not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Tài khoản không tồn tại hoặc bị vô hiệu hóa"
        )
        
    new_payload = JwtFormat(
        sub=str(current_user.id),
        role=current_user.role
    )

    return {
        "access_token": auth.create_jwt(new_payload),
        "token_type": "bearer"
    }