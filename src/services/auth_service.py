from typing import Optional, Tuple
import os
import time
import bcrypt
import jwt
from datetime import datetime, timedelta, timezone
from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError, AutoReconnect, PyMongoError


class AuthService:
    """Simple username/password authentication using MongoDB and bcrypt."""

    def __init__(self):
        uri = os.getenv('MONGODB_URI', 'mongodb://localhost:27017')
        dbname = os.getenv('MONGODB_AUTH_DB', os.getenv('MONGODB_DB', 'recommender_auth'))
        self.jwt_secret = os.getenv('AUTH_JWT_SECRET', 'change-this-secret')
        self.jwt_ttl_minutes = int(os.getenv('AUTH_JWT_TTL_MINUTES', '60'))
        # Use short timeouts so UI doesn't hang if Mongo isn't available
        self.client = MongoClient(uri, serverSelectionTimeoutMS=3000, connectTimeoutMS=3000, socketTimeoutMS=3000)
        self.db = self.client[dbname]
        self.users = self.db['users']
        try:
            self.users.create_index('username', unique=True)
        except (ServerSelectionTimeoutError, AutoReconnect, PyMongoError) as exc:
            print(f"[AuthService] Warning: could not ensure index: {exc}")

    def register(self, username: str, password: str, email: Optional[str] = None) -> bool:
        if not username or not password:
            return False
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        try:
            self.users.insert_one({'username': username, 'password_hash': hashed, 'email': email, 'email_verified': False})
            return True
        except (ServerSelectionTimeoutError, AutoReconnect, PyMongoError) as exc:
            print(f"[AuthService] Warning: register failed: {exc}")
            return False

    def authenticate(self, username: str, password: str) -> bool:
        try:
            doc = self.users.find_one({'username': username})
        except (ServerSelectionTimeoutError, AutoReconnect, PyMongoError) as exc:
            print(f"[AuthService] Warning: authenticate failed: {exc}")
            return False
        if not doc:
            return False
        stored: bytes = doc.get('password_hash', b'')
        try:
            return bcrypt.checkpw(password.encode('utf-8'), stored)
        except Exception:
            return False

    def issue_session_token(self, username: str) -> Optional[str]:
        try:
            now = datetime.now(timezone.utc)
            exp = now + timedelta(minutes=self.jwt_ttl_minutes)
            payload = {'sub': username, 'iat': int(now.timestamp()), 'exp': int(exp.timestamp())}
            token = jwt.encode(payload, self.jwt_secret, algorithm='HS256')
            return token
        except Exception as exc:
            print(f"[AuthService] Warning: issue_session_token failed: {exc}")
            return None

    def verify_session_token(self, token: str) -> Optional[str]:
        try:
            payload = jwt.decode(token, self.jwt_secret, algorithms=['HS256'])
            return payload.get('sub')
        except Exception:
            return None

    def generate_email_verification_token(self, username: str) -> Optional[str]:
        # simple signed token using JWT
        try:
            now = datetime.now(timezone.utc)
            exp = now + timedelta(hours=24)
            payload = {'sub': username, 'scope': 'verify_email', 'exp': int(exp.timestamp())}
            return jwt.encode(payload, self.jwt_secret, algorithm='HS256')
        except Exception:
            return None

    def verify_email_with_token(self, token: str) -> bool:
        try:
            payload = jwt.decode(token, self.jwt_secret, algorithms=['HS256'])
            if payload.get('scope') != 'verify_email':
                return False
            username = payload.get('sub')
            self.users.update_one({'username': username}, {'$set': {'email_verified': True}})
            return True
        except Exception as exc:
            print(f"[AuthService] Warning: verify email failed: {exc}")
            return False

    def generate_password_reset_token(self, username: str) -> Optional[str]:
        try:
            now = datetime.now(timezone.utc)
            exp = now + timedelta(minutes=30)
            payload = {'sub': username, 'scope': 'password_reset', 'exp': int(exp.timestamp())}
            return jwt.encode(payload, self.jwt_secret, algorithm='HS256')
        except Exception:
            return None

    def reset_password_with_token(self, token: str, new_password: str) -> bool:
        try:
            payload = jwt.decode(token, self.jwt_secret, algorithms=['HS256'])
            if payload.get('scope') != 'password_reset':
                return False
            username = payload.get('sub')
            salt = bcrypt.gensalt()
            hashed = bcrypt.hashpw(new_password.encode('utf-8'), salt)
            res = self.users.update_one({'username': username}, {'$set': {'password_hash': hashed}})
            return res.modified_count >= 1
        except Exception as exc:
            print(f"[AuthService] Warning: reset password failed: {exc}")
            return False


