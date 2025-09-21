from typing import Dict
from ..models.user import UserProfile
from .skill_graph_service import SkillGraphService

class SkillGapService:
    def __init__(self):
        self.graph = SkillGraphService()

    def analyze(self, profile: UserProfile) -> Dict:
        return self.graph.get_skill_gaps(profile.current_skills, profile.target_role)
