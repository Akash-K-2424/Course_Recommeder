from typing import List, Dict
from ..models.skill import SkillGraph, Skill, SkillCategory

class SkillGraphService:
    """Service to manage the skill graph and compute paths and gaps."""

    def __init__(self):
        self.graph = SkillGraph()
        self._bootstrap_default_skills()

    def _bootstrap_default_skills(self):
        # Minimal seed graph
        skills = [
            Skill('python', 'Python', SkillCategory.PROGRAMMING, 'General-purpose programming language', 1, [], ['pandas', 'numpy'], ['data_scientist', 'ml_engineer']),
            Skill('statistics', 'Statistics', SkillCategory.STATISTICS, 'Descriptive and inferential statistics', 1, [], ['probability'], ['data_scientist']),
            Skill('probability', 'Probability', SkillCategory.MATHEMATICS, 'Probability theory basics', 2, ['statistics'], [], ['data_scientist']),
            Skill('machine_learning', 'Machine Learning', SkillCategory.MACHINE_LEARNING, 'ML algorithms and modeling', 3, ['python', 'statistics'], ['deep_learning'], ['data_scientist','ml_engineer']),
            Skill('deep_learning', 'Deep Learning', SkillCategory.MACHINE_LEARNING, 'Neural networks and DL', 4, ['machine_learning'], ['nlp'], ['ml_engineer']),
            Skill('sql', 'SQL', SkillCategory.DATABASE, 'Query relational databases', 1, [], [], ['data_scientist','backend_developer']),
            Skill('pandas', 'Pandas', SkillCategory.DATA_SCIENCE, 'Data analysis library', 2, ['python'], [], ['data_scientist']),
        ]
        for s in skills:
            self.graph.add_skill(s)

    def get_learning_path(self, current_skills: List[str], target_skill: str) -> List[str]:
        return self.graph.get_learning_path(current_skills, target_skill)

    def get_skill_gaps(self, current_skills: List[str], target_role: str) -> Dict[str, List[str]]:
        return self.graph.get_skill_gaps(current_skills, target_role)
