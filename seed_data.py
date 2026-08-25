import sys
from sqlalchemy.orm import Session
from app.db.database import engine, Base
from app.models.__init__ import UserModel, ClubModel, ClubMemberModel, ClubActivityModel
from app.services.auth import hash_pass
from datetime import datetime

def seed():
    Base.metadata.create_all(bind=engine)
    with Session(engine) as db:
        if db.query(UserModel).first():
            print("Data already seeded.")
            return

        print("Seeding users...")
        user1 = UserModel(email="admin@test.com", password_hash=hash_pass("123456"), full_name="Admin", role="ADMIN", is_active=True)
        user2 = UserModel(email="owner@test.com", password_hash=hash_pass("123456"), full_name="Club Owner", role="USER", is_active=True)
        user3 = UserModel(email="member@test.com", password_hash=hash_pass("123456"), full_name="Club Member", role="USER", is_active=True)
        db.add_all([user1, user2, user3])
        db.commit()

        print("Seeding clubs...")
        club1 = ClubModel(name="Lập trình", description="CLB IT", owner_id=user2.id, is_deleted=False)
        db.add(club1)
        db.commit()

        print("Seeding members...")
        member1 = ClubMemberModel(club_id=club1.id, user_id=user3.id, role="MEMBER")
        db.add(member1)
        db.commit()

        print("Seeding activities...")
        act1 = ClubActivityModel(club_id=club1.id, title="Hop CLB", description="Hop hang tuan", due_date=datetime.now(), priority="HIGH", status="TODO", assignee_id=user3.id)
        db.add(act1)
        db.commit()
        
        print("Done!")

if __name__ == "__main__":
    seed()
