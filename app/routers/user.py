from fastapi import APIRouter,Depends,HTTPException,status,Request,Query
from app.core.config import setting
from datetime import datetime,timedelta,timezone
import bcrypt
import jwt
from jwt.exceptions import InvalidTokenError
from app.schemas.jwt import JwtFormat

from app.db.database import get_db
from sqlalchemy.orm import Session
from app.services import user,auth
from app.schemas.__init__ import CreateUser,BaseResponse,UserLogin,UserResponse

from app.models.__init__ import UserModel

from app.dependencies.user import get_current_user,require_admin

router = APIRouter()

@router.get("/users/me",tags=["user"])
def profile(request: Request, current_user: UserModel = Depends(get_current_user)):
    response = BaseResponse.create(
        status.HTTP_200_OK,
        "Đã lấy thành công profile",
        UserResponse.model_validate(current_user).model_dump(),
        None,
        None,
        request.url.path
    )

    return response

@router.get("/users",tags=["user"])
def get_users(request: Request, keyword: str|None = None, current_user: UserModel = Depends(require_admin),db: Session = Depends(get_db)):
    get_result = user.get_all(db,keyword)
    serialized_users = [UserResponse.model_validate(u).model_dump() for u in get_result]

    response = BaseResponse.create(
        status.HTTP_200_OK,
        "Đã lấy thành công tất cả người dùng",
        serialized_users,
        None,
        None,
        request.url.path
    )

    return response