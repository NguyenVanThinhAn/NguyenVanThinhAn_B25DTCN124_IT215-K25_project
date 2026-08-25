import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.schemas.user import UserRoles
from app.db.database import LocalSession
from app.models.user import UserModel

def test():
    db = LocalSession()
    user = db.query(UserModel).filter(UserModel.email == "test_user_1@example.com").first()
    if user:
        print("User role from DB:", repr(user.role))
    else:
        print("User not found in DB")
    db.close()

if __name__ == "__main__":
    test()
