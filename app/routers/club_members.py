from fastapi import APIRouter,Depends,HTTPException,status,Request,Query,Path
from app.core.config import setting
from datetime import datetime,timedelta,timezone
import bcrypt
import jwt
from jwt.exceptions import InvalidTokenError
from app.schemas.jwt import JwtFormat

from app.db.database import get_db
from sqlalchemy.orm import Session
from app.services import user,auth,club,security,club_members
from app.schemas.__init__ import CreateUser,BaseResponse,UserLogin,CreateClub,UpdateClub,CreateMemberClub

from app.models.__init__ import UserModel

from app.dependencies.user import get_current_user,require_admin

import logging

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/clubs/{id}/members",tags=["club_member"])
def add_member(data_in: CreateMemberClub, request: Request, id: int = Path(...,ge=1), current_user: UserModel = Depends(get_current_user), db: Session = Depends(get_db)):
    security.is_owner(current_user,id)
    add_result = club_members.add(db,data_in,id)
    club.log_action(db, id, current_user.id, f"Thêm thành viên {add_result.user_id}")

    response = BaseResponse.create(
        status.HTTP_201_CREATED,
        "Đã thêm member thành công vào club",
        add_result,
        None,
        None,
        request.url.path
    )
    logger.info(f"Đã thêm member {add_result.user_id} vào club {id}")
    return response

@router.get("/clubs/{id}/members",tags=["club_member"])
def get_members(request: Request, id: int = Path(...,ge=1), current_user: UserModel = Depends(get_current_user), db: Session = Depends(get_db)):
    security.member_or_owner(current_user,id)

    get_result = club_members.get_club_members(db,id)

    response = BaseResponse.create(
        status.HTTP_200_OK,
        "Đã hiển thị danh sách member",
        get_result,
        None,
        None,
        request.url.path
    )

    return response

@router.delete("/clubs/{id}/members/{user_id}",tags=["club_member"])
def delete_member(request: Request, id: int = Path(...,ge=1), user_id: int = Path(...,ge=1), current_user: UserModel = Depends(get_current_user), db: Session = Depends(get_db)):
    security.is_owner(current_user,id)
    delete_result = club_members.delete_member(db,user_id,id)
    club.log_action(db, id, current_user.id, f"Xóa thành viên {user_id}")

    response = BaseResponse.create(
        status.HTTP_200_OK,
        "Đã xóa member khỏi câu lạc bộ",
        f"Kết quả xóa member khỏi club: {delete_result}",
        None,
        None,
        request.url.path
    )
    logger.info(f"Đã kick member {user_id} ra khỏi club {id}")
    return response