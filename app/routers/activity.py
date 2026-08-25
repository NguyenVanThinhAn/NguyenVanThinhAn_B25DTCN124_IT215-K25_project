from fastapi import APIRouter,Depends,HTTPException,status,Request,Query,Path
from app.core.config import setting
from datetime import datetime,timedelta,timezone
import bcrypt
import jwt
from jwt.exceptions import InvalidTokenError
from app.schemas.jwt import JwtFormat

from app.db.database import get_db
from sqlalchemy.orm import Session
from app.services import user,auth,club,security,club_members,activity
from app.schemas.__init__ import CreateUser,BaseResponse,UserLogin,CreateClub,UpdateClub,CreateMemberClub,CreateActivity,UpdateActivity,UpdateStatusPriority,Status,Priorities

from app.models.__init__ import UserModel

from app.dependencies.user import get_current_user,require_admin

import logging

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/clubs/{id}/activities", tags=["activities"])
def add_activities(data_in: CreateActivity, request: Request, id: int = Path(...,ge=1), current_user: UserModel = Depends(get_current_user), db: Session = Depends(get_db)):
    security.member_or_owner(current_user,id)
    add_result = activity.add(db,id,current_user,data_in)

    response = BaseResponse.create(
        status.HTTP_201_CREATED,
        "Đã thêm activities",
        add_result,
        None,
        None,
        request.url.path
    )

    logger.info(f"Đã thêm activities {add_result.id}")
    return response

@router.get("/clubs/{id}/activities",tags=["activities"])
def get_activities(
    request: Request, 
    id: int = Path(...,ge=1),
    status_filter: Status | None = Query(None, alias="status"),
    priority_filter: Priorities | None = Query(None, alias="priority"),
    assignee_id: int | None = Query(None, ge=1),
    title: str | None = Query(None),
    page: int = Query(1, ge=1),
    element_per_page: int = Query(10, ge=1, le=100),
    sort_by: str | None = Query(None, description="Tùy chọn: created_at hoặc due_date"),
    order: str = Query("desc", description="Tùy chọn: asc hoặc desc"),
    current_user: UserModel = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    security.member_or_owner(current_user,id)
    get_result = activity.get_all(
        db, current_user, id, 
        status_filter, priority_filter, assignee_id, title, 
        page, element_per_page, sort_by, order
    )

    response = BaseResponse.create(
        status.HTTP_200_OK,
        "Đã hiển thị",
        get_result,
        None,
        None,
        request.url.path
    )

    return response


@router.get("/activities/{id}",tags=["activities"])
def get_info(request: Request, id: int = Path(...,ge=1), current_user: UserModel = Depends(get_current_user), db: Session = Depends(get_db)):
    get_result = activity.activity_info(db, id, current_user)

    response = BaseResponse.create(
        status.HTTP_200_OK,
        "Đã hiển thị",
        get_result,
        None,
        None,
        request.url.path
    )

    return response

@router.patch("/activities/{id}",tags=["activities"])
def update_activity(data_in: UpdateActivity,request: Request, id: int = Path(...,ge=1), current_user: UserModel = Depends(get_current_user), db: Session = Depends(get_db)):
    patch_result = activity.update(db, id, current_user, data_in)

    response = BaseResponse.create(
        status.HTTP_200_OK,
        "Đã sửa thành công",
        patch_result,
        None,
        None,
        request.url.path
    )

    logger.info(f"Đã sửa activities {id}")
    return response

@router.delete("/activities/{id}",tags=["activities"])
def delete_activity(request: Request, id: int = Path(...,ge=1), current_user: UserModel = Depends(get_current_user), db: Session = Depends(get_db)):
    delete_result = activity.deleted(db, current_user, id)

    response = BaseResponse.create(
        status.HTTP_200_OK,
        "Đã xóa thành công",
        f"delete result: {delete_result}",
        None,
        None,
        request.url.path
    )

    logger.info(f"Đã xóa activities {id}")
    return response

@router.post("/activities/{id}",tags=["activities"])
def assignee(request: Request, id: int = Path(...,ge=1), member_id: int = Query(..., ge=1), current_user: UserModel = Depends(get_current_user), db: Session = Depends(get_db)):
    change_result = activity.assignee(db, current_user, id, member_id)

    response = BaseResponse.create(
        status.HTTP_200_OK,
        "Đã giao việc thành công",
        change_result,
        None,
        None,
        request.url.path
    )

    logger.info(f"Đã sửa activities {id}")
    return response

@router.patch("/activities/{id}/status-priority", tags=["activities"])
def change_status_priority(data_in: UpdateStatusPriority, request: Request, id: int = Path(...,ge=1), current_user: UserModel = Depends(get_current_user), db: Session = Depends(get_db)):
    patch_result = activity.update_status_priority(db, id, current_user, data_in)

    response = BaseResponse.create(
        status.HTTP_200_OK,
        "Đã cập nhật trạng thái và độ ưu tiên thành công",
        patch_result,
        None,
        None,
        request.url.path
    )

    logger.info(f"Đã cập nhật status/priority activities {id}")
    return response
from fastapi import UploadFile, File
import os
import uuid
from app.schemas.activity import CreateComment, CommentResponse, AttachmentResponse

@router.post("/activities/{id}/comments", tags=["activities"], response_model=None)
def add_comment(data_in: CreateComment, request: Request, id: int = Path(...,ge=1), current_user: UserModel = Depends(get_current_user), db: Session = Depends(get_db)):
    result = activity.add_comment(db, id, current_user, data_in)
    return BaseResponse.create(
        status.HTTP_201_CREATED,
        "Đã thêm bình luận",
        CommentResponse.model_validate(result).model_dump(),
        None,
        None,
        request.url.path
    )

@router.get("/activities/{id}/comments", tags=["activities"], response_model=None)
def get_comments(request: Request, id: int = Path(...,ge=1), current_user: UserModel = Depends(get_current_user), db: Session = Depends(get_db)):
    result = activity.get_comments(db, id, current_user)
    serialized = [CommentResponse.model_validate(c).model_dump() for c in result]
    return BaseResponse.create(
        status.HTTP_200_OK,
        "Danh sách bình luận",
        serialized,
        None,
        None,
        request.url.path
    )

@router.post("/activities/{id}/attachments", tags=["activities"], response_model=None)
def upload_attachment(request: Request, id: int = Path(...,ge=1), file: UploadFile = File(...), current_user: UserModel = Depends(get_current_user), db: Session = Depends(get_db)):
    if file.size > 5 * 1024 * 1024:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "File quá lớn. Tối đa 5MB.")
    
    ext = file.filename.split(".")[-1]
    allowed_exts = ["png", "jpg", "jpeg", "pdf", "docx", "xlsx"]
    if ext.lower() not in allowed_exts:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Định dạng file không hỗ trợ.")
    
    file_name = f"{uuid.uuid4()}.{ext}"
    file_path = os.path.join("static/uploads", file_name)
    
    with open(file_path, "wb") as f:
        f.write(file.file.read())
        
    file_url = f"/static/uploads/{file_name}"
    
    result = activity.add_attachment(db, id, current_user, file.filename, file_url)
    return BaseResponse.create(
        status.HTTP_201_CREATED,
        "Đã tải lên tệp đính kèm",
        AttachmentResponse.model_validate(result).model_dump(),
        None,
        None,
        request.url.path
    )

@router.get("/activities/{id}/attachments", tags=["activities"], response_model=None)
def get_attachments(request: Request, id: int = Path(...,ge=1), current_user: UserModel = Depends(get_current_user), db: Session = Depends(get_db)):
    result = activity.get_attachments(db, id, current_user)
    serialized = [AttachmentResponse.model_validate(a).model_dump() for a in result]
    return BaseResponse.create(
        status.HTTP_200_OK,
        "Danh sách tệp đính kèm",
        serialized,
        None,
        None,
        request.url.path
    )
