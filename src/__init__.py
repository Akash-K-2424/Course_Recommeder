"""
AI-Powered Personalized Learning Path Recommender
Core package for recommendation system
"""

from .models import UserProfile, Course, Recommendation, LearningPath, Skill, SkillGraph
from .services import RecommendationEngine, ContentBasedFiltering, CollaborativeFiltering, SkillGraphService

__version__ = "1.0.0"
__author__ = "AI Learning Path Recommender Team"

__all__ = [
    'UserProfile', 'Course', 'Recommendation', 'LearningPath', 'Skill', 'SkillGraph',
    'RecommendationEngine', 'ContentBasedFiltering', 'CollaborativeFiltering', 'SkillGraphService'
]
