from typing import List, Dict, Optional
import os
from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError, AutoReconnect, PyMongoError
from ..models.course import Course
from ..models.user import User, UserProfile
from ..models.recommendation import LearningPath

class DatabaseService:
    """Abstraction over MongoDB for users, courses, and paths."""

    def __init__(self):
        uri = os.getenv('MONGODB_URI', 'mongodb://localhost:27017')
        dbname = os.getenv('MONGODB_DB', 'recommender')
        # Keep a bounded selection timeout so failures return quickly
        self.client = MongoClient(uri, serverSelectionTimeoutMS=3000, connectTimeoutMS=3000, socketTimeoutMS=3000)
        self.db = self.client[dbname]
        self.users = self.db['users']
        self.courses = self.db['courses']
        self.paths = self.db['paths']

    def upsert_course(self, course: Course):
        self.courses.update_one({'course_id': course.course_id}, {'$set': course.to_dict()}, upsert=True)

    def upsert_user(self, user: User):
        self.users.update_one({'user_id': user.user_id}, {'$set': user.to_dict()}, upsert=True)

    def save_path(self, path: LearningPath):
        self.paths.update_one({'path_id': path.path_id}, {'$set': path.to_dict()}, upsert=True)

    def get_courses(self) -> List[Course]:
        try:
            return [Course.from_dict(d) for d in self.courses.find({})]
        except (ServerSelectionTimeoutError, AutoReconnect, PyMongoError) as e:
            print(f"[DatabaseService] Warning: Could not fetch courses from MongoDB: {e}")
            return []

    def get_user(self, user_id: str) -> Optional[User]:
        try:
            doc = self.users.find_one({'user_id': user_id})
        except (ServerSelectionTimeoutError, AutoReconnect, PyMongoError) as e:
            print(f"[DatabaseService] Warning: Could not fetch user from MongoDB: {e}")
            return None
        if not doc:
            return None
        return User.from_dict(doc)
