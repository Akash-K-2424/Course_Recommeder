from dataclasses import dataclass, field
from typing import List, Dict, Optional
from datetime import datetime
from enum import Enum

class DifficultyLevel(Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"

class CoursePlatform(Enum):
    COURSERA = "coursera"
    UDEMY = "udemy"
    NPTEL = "nptel"
    EDX = "edx"
    KAGGLE = "kaggle"

@dataclass
class CourseCategory:
    """Course category/topic"""
    category_id: str
    name: str
    description: str
    parent_category: Optional[str] = None
    keywords: List[str] = field(default_factory=list)

@dataclass
class Course:
    """Course entity"""
    course_id: str
    title: str
    description: str
    platform: CoursePlatform
    url: str
    instructor: str
    duration_hours: float
    difficulty: DifficultyLevel
    rating: float
    num_reviews: int
    price: float
    language: str = "English"
    prerequisites: List[str] = field(default_factory=list)
    skills_taught: List[str] = field(default_factory=list)
    categories: List[str] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)
    syllabus: List[str] = field(default_factory=list)
    learning_outcomes: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict:
        return {
            'course_id': self.course_id,
            'title': self.title,
            'description': self.description,
            'platform': self.platform.value,
            'url': self.url,
            'instructor': self.instructor,
            'duration_hours': self.duration_hours,
            'difficulty': self.difficulty.value,
            'rating': self.rating,
            'num_reviews': self.num_reviews,
            'price': self.price,
            'language': self.language,
            'prerequisites': self.prerequisites,
            'skills_taught': self.skills_taught,
            'categories': self.categories,
            'tags': self.tags,
            'syllabus': self.syllabus,
            'learning_outcomes': self.learning_outcomes,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Course':
        return cls(
            course_id=data['course_id'],
            title=data['title'],
            description=data['description'],
            platform=CoursePlatform(data['platform']),
            url=data['url'],
            instructor=data['instructor'],
            duration_hours=data['duration_hours'],
            difficulty=DifficultyLevel(data['difficulty']),
            rating=data['rating'],
            num_reviews=data['num_reviews'],
            price=data['price'],
            language=data.get('language', 'English'),
            prerequisites=data.get('prerequisites', []),
            skills_taught=data.get('skills_taught', []),
            categories=data.get('categories', []),
            tags=data.get('tags', []),
            syllabus=data.get('syllabus', []),
            learning_outcomes=data.get('learning_outcomes', []),
            created_at=datetime.fromisoformat(data.get('created_at', datetime.now().isoformat())),
            updated_at=datetime.fromisoformat(data.get('updated_at', datetime.now().isoformat()))
        )
