from fastapi import HTTPException,status
from sqlalchemy.orm import Session, joinedload
from app.models.__init__ import UserModel,ClubModel,ClubMemberModel,ClubActivityModel
from app.schemas.__init__ import CreateClub,UpdateClub,CreateActivity,UpdateActivity,UpdateStatusPriority
from datetime import datetime,timezone
from app.services import security

def add(db: Session, club_id_in: int, current_player: UserModel, data_in: CreateActivity):
    club = db.query(ClubModel).filter(ClubModel.id == club_id_in).first()

    if not club:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy club"
        )

    assignee = db.query(UserModel).filter(UserModel.id == data_in.assignee_id).first()

    if not assignee:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy assignee"
        )

    
    security.member_or_owner(current_player,club_id_in)
    security.member_or_owner(assignee, club_id_in)
    if security.is_member(current_player,club_id_in,True) and (current_player.id != data_in.assignee_id):
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            detail="Không có quyền"
        )

    new_activities = ClubActivityModel(
        club_id=club_id_in,
        title=data_in.title,
        description=data_in.description,
        due_date=data_in.due_date,
        priority=data_in.priority,
        status=data_in.status,
        assignee_id=data_in.assignee_id,
    )

    db.add(new_activities)

    try:
        db.commit()
    except:
        db.rollback()
        raise

    db.refresh(new_activities)

    return new_activities

def get_all(
    db: Session, 
    current_user: UserModel, 
    club_id: int, 
    status_filter: str | None = None, 
    priority_filter: str | None = None, 
    assignee_id: int | None = None, 
    title: str | None = None,
    page: int = 1,
    element_per_page: int = 10,
    sort_by: str | None = None,
    order: str = "desc"
):
    query = db.query(ClubActivityModel).filter(ClubActivityModel.club_id == club_id)

    if status_filter:
        query = query.filter(ClubActivityModel.status == status_filter)
    if priority_filter:
        query = query.filter(ClubActivityModel.priority == priority_filter)
    if assignee_id:
        query = query.filter(ClubActivityModel.assignee_id == assignee_id)
    if title:
        query = query.filter(ClubActivityModel.title.ilike(f"%{title}%"))

    # Sorting logic
    if sort_by == "created_at":
        if order == "asc":
            query = query.order_by(ClubActivityModel.created_at.asc())
        else:
            query = query.order_by(ClubActivityModel.created_at.desc())
    elif sort_by == "due_date":
        if order == "asc":
            query = query.order_by(ClubActivityModel.due_date.asc())
        else:
            query = query.order_by(ClubActivityModel.due_date.desc())
    else:
        # Default sorting if not provided or invalid
        query = query.order_by(ClubActivityModel.created_at.desc())

    # Pagination logic using SQLAlchemy offset & limit
    offset = (page - 1) * element_per_page
    activities = query.offset(offset).limit(element_per_page).all()
    
    return activities

def activity_info(db: Session, activity_id: int, current_user: UserModel):
    activities = db.query(ClubActivityModel).filter(ClubActivityModel.id == activity_id).first()

    if not activities:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy club"
        )

    security.member_or_owner(current_user,activities.club_id)
    return activities

def update(db:Session, activity_id: int, current_user: UserModel, data_in: UpdateActivity):
    activities = db.query(ClubActivityModel).filter(ClubActivityModel.id == activity_id).first()
    
    if not activities:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy club"
        )

    security.member_or_owner(current_user,activities.club_id)
    if security.is_member(current_user,activities.club_id,True) and (activities.assignee_id != current_user.id):
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            detail="Không có quyền"
        )

    for i,v in data_in.model_dump(exclude_unset=True).items():
        setattr(activities,i,v)

    activities.updated_at = datetime.now(timezone.utc)

    try:
        db.commit()
    except:
        db.rollback()
        raise

    db.refresh(activities)
    return activities

def deleted(db: Session, current_user: UserModel, activity_id: int):
    activities = db.query(ClubActivityModel).filter(ClubActivityModel.id == activity_id).first()

    if not activities:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy activity"
        )
    
    security.is_owner(current_user,activities.club_id)

    db.delete(activities)

    try:
        db.commit()
    except:
        db.rollback()
        raise

    return True

def assignee(db: Session, current_user: UserModel, activity_id: int, assigneer_id: int):
    activities = db.query(ClubActivityModel).filter(ClubActivityModel.id == activity_id).first()
    
    if not activities:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy club"
        )
    
    security.is_owner(current_user,activities.club_id)

    member = db.query(UserModel).filter(UserModel.id == assigneer_id).first()

    if not member:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy người dùng"
        )

    security.member_or_owner(member,activities.club_id)

    activities.assignee_id = assigneer_id

    try:
        db.commit()
    except:
        db.rollback()
        raise

    db.refresh(activities)
    return activities

def update_status_priority(db: Session, activity_id: int, current_user: UserModel, data_in: UpdateStatusPriority):
    activities = db.query(ClubActivityModel).filter(ClubActivityModel.id == activity_id).first()
    
    if not activities:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy activity"
        )

    security.member_or_owner(current_user,activities.club_id)
    if security.is_member(current_user,activities.club_id,True) and (activities.assignee_id != current_user.id):
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            detail="Không có quyền"
        )

    activities.status = data_in.status
    activities.priority = data_in.priority
    activities.updated_at = datetime.now(timezone.utc)

    try:
        db.commit()
    except:
        db.rollback()
        raise

    db.refresh(activities)
    return activities
from app.models.activity import ActivityCommentModel, ActivityAttachmentModel
from app.schemas.activity import CreateComment

def add_comment(db: Session, activity_id: int, current_user: UserModel, data_in: CreateComment):
    activity = db.query(ClubActivityModel).filter(ClubActivityModel.id == activity_id).first()
    if not activity:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Không tìm thấy activity")
    
    security.member_or_owner(current_user, activity.club_id)
    
    comment = ActivityCommentModel(activity_id=activity_id, user_id=current_user.id, content=data_in.content)
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment

def get_comments(db: Session, activity_id: int, current_user: UserModel):
    activity = db.query(ClubActivityModel).filter(ClubActivityModel.id == activity_id).first()
    if not activity:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Không tìm thấy activity")
    
    security.member_or_owner(current_user, activity.club_id)
    return db.query(ActivityCommentModel).filter(ActivityCommentModel.activity_id == activity_id).order_by(ActivityCommentModel.created_at.desc()).all()

def add_attachment(db: Session, activity_id: int, current_user: UserModel, file_name: str, file_url: str):
    activity = db.query(ClubActivityModel).filter(ClubActivityModel.id == activity_id).first()
    if not activity:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Không tìm thấy activity")
    
    security.member_or_owner(current_user, activity.club_id)
    
    attachment = ActivityAttachmentModel(activity_id=activity_id, user_id=current_user.id, file_name=file_name, file_url=file_url)
    db.add(attachment)
    db.commit()
    db.refresh(attachment)
    return attachment

def get_attachments(db: Session, activity_id: int, current_user: UserModel):
    activity = db.query(ClubActivityModel).filter(ClubActivityModel.id == activity_id).first()
    if not activity:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Không tìm thấy activity")
    
    security.member_or_owner(current_user, activity.club_id)
    return db.query(ActivityAttachmentModel).filter(ActivityAttachmentModel.activity_id == activity_id).all()
