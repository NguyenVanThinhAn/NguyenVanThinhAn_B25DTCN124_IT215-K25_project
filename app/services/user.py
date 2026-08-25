from sqlalchemy import or_
from sqlalchemy.orm import Session
from app.models.__init__ import UserModel
from app.schemas.__init__ import CreateUser
from datetime import datetime

def add(db: Session, user_in: CreateUser):
    new_user = UserModel(
        email=user_in.email,
        password_hash=user_in.password_hash,
        full_name=user_in.full_name,
        role=user_in.role,
        is_active=user_in.is_active,
    )

    db.add(new_user)

    try:
        db.commit()
    except:
        db.rollback()
        raise

    db.refresh(new_user)
    return new_user

def get_all(db: Session, keyword: str | None = None):
    query = db.query(UserModel)
    if keyword:
        query = query.filter(
            or_(
                UserModel.full_name.ilike(f"%{keyword}%"),
                UserModel.email.ilike(f"%{keyword}%"),
                UserModel.is_active == keyword
            )
        )
    return query.all()