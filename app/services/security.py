from fastapi import HTTPException,status,Request
from app.models.__init__ import ClubModel,UserModel
from sqlalchemy.orm import Session

def is_owner(current_user: UserModel, club_id: id, skip_exception: bool = False):
    valid = False
    for club in current_user.owned_clubs:
        if club.id == club_id:
            valid = True
            break

    if skip_exception:
        return valid
    
    if not valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Không có quyền"
        )

def is_member(current_user: UserModel, club_id: id, skip_exception: bool = False):
    valid = False
    for club in current_user.joined_clubs:
        if club.club_id == club_id:
            valid = True
            break

    if skip_exception:
            return valid

    if not valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Không có quyền"
        )

def member_or_owner(current_user: UserModel, club_id: id):
    if is_member(current_user,club_id, True):
        return True

    if is_owner(current_user,club_id, True):
        return True

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Không có quyền"
    )