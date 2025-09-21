from typing import Optional
import uuid
from ..models.user import User, UserProfile
from .database_service import DatabaseService

class UserService:
    def __init__(self, db: Optional[DatabaseService] = None):
        self.db = db or DatabaseService()

    def create_or_update_user(self, username: str, email: str, profile: UserProfile) -> User:
        user = User(user_id=profile.user_id or str(uuid.uuid4()), username=username, email=email, profile=profile)
        self.db.upsert_user(user)
        return user

    def get_user(self, user_id: str) -> Optional[User]:
        return self.db.get_user(user_id)
