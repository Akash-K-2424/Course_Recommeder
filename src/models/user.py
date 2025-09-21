from dataclasses import dataclass, field
from typing import List, Dict, Optional
from datetime import datetime
import json

@dataclass
class UserProfile:
    """User profile containing skills, goals, and preferences"""
    user_id: str
    current_skills: List[str] = field(default_factory=list)
    target_role: str = ""
    experience_level: str = "beginner"  # beginner, intermediate, advanced
    learning_goals: List[str] = field(default_factory=list)
    preferred_duration: str = "flexible"  # short, medium, long, flexible
    preferred_platforms: List[str] = field(default_factory=list)
    completed_courses: List[str] = field(default_factory=list)
    skill_levels: Dict[str, float] = field(default_factory=dict)  # skill -> proficiency (0-1)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for database storage"""
        return {
            'user_id': self.user_id,
            'current_skills': self.current_skills,
            'target_role': self.target_role,
            'experience_level': self.experience_level,
            'learning_goals': self.learning_goals,
            'preferred_duration': self.preferred_duration,
            'preferred_platforms': self.preferred_platforms,
            'completed_courses': self.completed_courses,
            'skill_levels': self.skill_levels,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'UserProfile':
        """Create from dictionary"""
        return cls(
            user_id=data['user_id'],
            current_skills=data.get('current_skills', []),
            target_role=data.get('target_role', ''),
            experience_level=data.get('experience_level', 'beginner'),
            learning_goals=data.get('learning_goals', []),
            preferred_duration=data.get('preferred_duration', 'flexible'),
            preferred_platforms=data.get('preferred_platforms', []),
            completed_courses=data.get('completed_courses', []),
            skill_levels=data.get('skill_levels', {}),
            created_at=datetime.fromisoformat(data.get('created_at', datetime.now().isoformat())),
            updated_at=datetime.fromisoformat(data.get('updated_at', datetime.now().isoformat()))
        )

@dataclass
class User:
    """User entity"""
    user_id: str
    username: str
    email: str
    profile: UserProfile
    created_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict:
        return {
            'user_id': self.user_id,
            'username': self.username,
            'email': self.email,
            'profile': self.profile.to_dict(),
            'created_at': self.created_at.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'User':
        return cls(
            user_id=data['user_id'],
            username=data['username'],
            email=data['email'],
            profile=UserProfile.from_dict(data['profile']),
            created_at=datetime.fromisoformat(data.get('created_at', datetime.now().isoformat()))
        )
