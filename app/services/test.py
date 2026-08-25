import random
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.models import (
    UserModel,
    ClubModel,
    ClubMemberModel,
    ClubActivityModel,
)

from app.schemas import (
    Status,
    Priorities,
    UserRoles,
)


def add_random_data(
    db: Session,
    max_users: int = 10,
    max_clubs: int = 5,
    max_activities: int = 20,
):
    #users

    users = []

    for i in range(max_users):
        user = UserModel(
            email=f"test_user_{i + 1}@example.com",
            password_hash="123456",
            full_name=f"Test User {i + 1}",
            role=UserRoles.ADMIN if i == 0 else UserRoles.USER,
            is_active=True,
        )

        db.add(user)
        users.append(user)

    db.flush()

    user_ids = [user.id for user in users]

    #clubs

    clubs = []

    for i in range(max_clubs):
        owner = random.choice(users)

        club = ClubModel(
            name=f"Test Club {i + 1}",
            description=f"Description for Test Club {i + 1}",
            owner_id=owner.id,
        )

        db.add(club)
        clubs.append(club)

    db.flush()

    club_ids = [club.id for club in clubs]

    # club members

    for club in clubs:

        # Số member của mỗi club
        member_count = random.randint(
            2,
            min(max_users, 5)
        )

        selected_users = random.sample(
            users,
            k=member_count
        )

        for user in selected_users:

            # Owner của club luôn là OWNER
            role = (
                "OWNER"
                if user.id == club.owner_id
                else "MEMBER"
            )

            member = ClubMemberModel(
                club_id=club.id,
                user_id=user.id,
                role=role,
            )

            db.add(member)

    db.flush()

    # club activities

    priorities = list(Priorities)
    statuses = list(Status)

    for i in range(max_activities):

        club_id = random.choice(club_ids)

        # Có thể không có người được giao
        assignee_id = (
            random.choice(user_ids)
            if random.random() > 0.2
            else None
        )

        activity = ClubActivityModel(
            club_id=club_id,
            title=f"Test Activity {i + 1}",
            description=f"Description for activity {i + 1}",

            due_date=datetime.utcnow()
            + timedelta(days=random.randint(-5, 30)),

            priority=random.choice(priorities),
            status=random.choice(statuses),

            assignee_id=assignee_id,
        )
        db.add(activity)
    db.commit()