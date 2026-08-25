from fastapi import APIRouter,Depends,HTTPException,status,Request,Query,Path
from app.core.config import setting
from datetime import datetime,timedelta,timezone
import bcrypt
import jwt
from jwt.exceptions import InvalidTokenError
from app.schemas.jwt import JwtFormat

from app.db.database import get_db
from sqlalchemy.orm import Session
from app.services import user,auth,club,security
from app.schemas.__init__ import CreateUser,BaseResponse,UserLogin,CreateClub,UpdateClub

from app.models.__init__ import UserModel

from app.dependencies.user import get_current_user,require_admin

import logging

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/clubs",tags=["Clubs"])
def create_club(club_in: CreateClub ,request: Request, current_user: UserModel = Depends(get_current_user),db: Session = Depends(get_db)):
    add_result = club.add(db, club_in,current_user)

    response = BaseResponse.create(
        status.HTTP_201_CREATED,
        "Đã tạo club mới",
        add_result,
        None,
        None,
        request.url.path
    )
    logger.info(f"đã tạo club {add_result.id}")
    return response

@router.get("/clubs",tags=["Clubs"])
def get_all(request: Request, filter: str|None = None, current_user: UserModel = Depends(get_current_user),db: Session = Depends(get_db)):
    search_result = club.get_current_club(db,current_user,filter)

    response = BaseResponse.create(
        status.HTTP_200_OK,
        "Đã tìm thấy các club hiện tại",
        search_result,
        None,
        None,
        request.url.path
    )
    return response

@router.get("/clubs/{id}",tags=["Clubs"])
def get_info(request: Request,id: int = Path(...,ge=1), current_user: UserModel = Depends(get_current_user),db: Session = Depends(get_db)):
    get_result = club.club_info(db,current_user,id)

    response = BaseResponse.create(
        status.HTTP_200_OK,
        "Đã hiển thị",
        get_result,
        None,
        None,
        request.url.path
    )

    return response

@router.put("/clubs",tags=["Clubs"])
def rewrite(data_in: UpdateClub,request: Request, club_id: int = Query(...,ge=1), current_user: UserModel = Depends(get_current_user),db: Session = Depends(get_db)):
    security.is_owner(current_user,club_id)
    rewrite_result = club.rewrite(db,club_id,data_in)
    club.log_action(db, club_id, current_user.id, "Ghi đè thông tin câu lạc bộ")

    response = BaseResponse.create(
        status.HTTP_200_OK,
        "Đã sửa thành công",
        rewrite_result,
        None,
        None,
        request.url.path
    )
    logger.info(f"đã ghi đè club {club_id}")
    return response

@router.patch("/clubs",tags=["Clubs"])
def patch_club(data_in: UpdateClub,request: Request, club_id: int = Query(...,ge=1), current_user: UserModel = Depends(get_current_user),db: Session = Depends(get_db)):
    security.is_owner(current_user,club_id)
    rewrite_result = club.update(db,club_id,data_in)
    club.log_action(db, club_id, current_user.id, "Sửa thông tin câu lạc bộ")

    response = BaseResponse.create(
        status.HTTP_200_OK,
        "Đã sửa thành công",
        rewrite_result,
        None,
        None,
        request.url.path
    )
    logger.info(f"đã sửa club {club_id}")
    return response

@router.delete("/clubs",tags=["Clubs"])
def delete_club(request: Request, club_id: int = Query(...,ge=1), current_user: UserModel = Depends(get_current_user),db: Session = Depends(get_db)):
    security.is_owner(current_user,club_id)
    delete_result = club.delete(db,club_id)
    club.log_action(db, club_id, current_user.id, "Xóa câu lạc bộ")

    response = BaseResponse.create(
        status.HTTP_200_OK,
        "Đã xóa thành công",
        f"Kết quả xóa club: {delete_result}",
        None,
        None,
        request.url.path
    )
    logger.info(f"đã xóa club {club_id}")
    return response

@router.get("/clubs/{id}/logs",tags=["Clubs"])
def get_logs(request: Request, id: int = Path(...,ge=1), current_user: UserModel = Depends(get_current_user),db: Session = Depends(get_db)):
    security.is_owner(current_user,id)
    logs = db.query(club.ClubLogModel).filter(club.ClubLogModel.club_id == id).order_by(club.ClubLogModel.created_at.desc()).all()
    return BaseResponse.create(
        status.HTTP_200_OK,
        "Lịch sử hoạt động",
        logs,
        None,
        None,
        request.url.path
    )