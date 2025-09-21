from dataclasses import dataclass, field
from typing import List, Dict, Optional
from datetime import datetime
from enum import Enum

class RecommendationType(Enum):
    CONTENT_BASED = "content_based"
    COLLABORATIVE = "collaborative"
    HYBRID = "hybrid"
    GRAPH_BASED = "graph_based"

@dataclass
class Recommendation:
    """Individual course recommendation"""
    course_id: str
    score: float
    reason: str
    recommendation_type: RecommendationType
    confidence: float = 0.0
    metadata: Dict = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        return {
            'course_id': self.course_id,
            'score': self.score,
            'reason': self.reason,
            'recommendation_type': self.recommendation_type.value,
            'confidence': self.confidence,
            'metadata': self.metadata
        }

@dataclass
class LearningPath:
    """Complete learning path for a user"""
    user_id: str
    target_role: str
    path_id: str
    steps: List[Dict] = field(default_factory=list)  # Each step contains course recommendations
    estimated_duration: int = 0  # in weeks
    difficulty_progression: List[str] = field(default_factory=list)
    skills_covered: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    
    def add_step(self, step_name: str, courses: List[Recommendation], 
                 skills_learned: List[str], estimated_weeks: int):
        """Add a step to the learning path"""
        step = {
            'step_name': step_name,
            'courses': [rec.to_dict() for rec in courses],
            'skills_learned': skills_learned,
            'estimated_weeks': estimated_weeks,
            'order': len(self.steps) + 1
        }
        self.steps.append(step)
        self.skills_covered.extend(skills_learned)
        self.estimated_duration += estimated_weeks
    
    def to_dict(self) -> Dict:
        return {
            'user_id': self.user_id,
            'target_role': self.target_role,
            'path_id': self.path_id,
            'steps': self.steps,
            'estimated_duration': self.estimated_duration,
            'difficulty_progression': self.difficulty_progression,
            'skills_covered': self.skills_covered,
            'created_at': self.created_at.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'LearningPath':
        path = cls(
            user_id=data['user_id'],
            target_role=data['target_role'],
            path_id=data['path_id'],
            estimated_duration=data.get('estimated_duration', 0),
            difficulty_progression=data.get('difficulty_progression', []),
            skills_covered=data.get('skills_covered', []),
            created_at=datetime.fromisoformat(data.get('created_at', datetime.now().isoformat()))
        )
        path.steps = data.get('steps', [])
        return path

@dataclass
class SkillGapAnalysis:
    """Analysis of skill gaps for a user"""
    user_id: str
    target_role: str
    current_skills: List[str]
    required_skills: List[str]
    missing_skills: List[str]
    skill_priorities: Dict[str, float] = field(default_factory=dict)
    learning_paths: Dict[str, List[str]] = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        return {
            'user_id': self.user_id,
            'target_role': self.target_role,
            'current_skills': self.current_skills,
            'required_skills': self.required_skills,
            'missing_skills': self.missing_skills,
            'skill_priorities': self.skill_priorities,
            'learning_paths': self.learning_paths
        }
