from dataclasses import dataclass, field
from typing import List, Dict, Set, Tuple
import networkx as nx
from enum import Enum

class SkillCategory(Enum):
    PROGRAMMING = "programming"
    DATA_SCIENCE = "data_science"
    MACHINE_LEARNING = "machine_learning"
    WEB_DEVELOPMENT = "web_development"
    CLOUD_COMPUTING = "cloud_computing"
    DATABASE = "database"
    SOFT_SKILLS = "soft_skills"
    MATHEMATICS = "mathematics"
    STATISTICS = "statistics"

@dataclass
class Skill:
    """Individual skill entity"""
    skill_id: str
    name: str
    category: SkillCategory
    description: str
    difficulty_level: int = 1  # 1-5 scale
    prerequisites: List[str] = field(default_factory=list)
    related_skills: List[str] = field(default_factory=list)
    job_roles: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict:
        return {
            'skill_id': self.skill_id,
            'name': self.name,
            'category': self.category.value,
            'description': self.description,
            'difficulty_level': self.difficulty_level,
            'prerequisites': self.prerequisites,
            'related_skills': self.related_skills,
            'job_roles': self.job_roles
        }

class SkillGraph:
    """Graph-based representation of skills and their relationships"""
    
    def __init__(self):
        self.graph = nx.DiGraph()
        self.skills: Dict[str, Skill] = {}
    
    def add_skill(self, skill: Skill):
        """Add a skill to the graph"""
        self.skills[skill.skill_id] = skill
        self.graph.add_node(skill.skill_id, **skill.to_dict())
        
        # Add prerequisite edges
        for prereq in skill.prerequisites:
            if prereq in self.skills:
                self.graph.add_edge(prereq, skill.skill_id, relationship="prerequisite")
    
    def add_skill_relationship(self, skill1_id: str, skill2_id: str, relationship: str = "related"):
        """Add a relationship between two skills"""
        if skill1_id in self.skills and skill2_id in self.skills:
            self.graph.add_edge(skill1_id, skill2_id, relationship=relationship)
    
    def get_prerequisites(self, skill_id: str) -> List[str]:
        """Get all prerequisites for a skill"""
        if skill_id not in self.graph:
            return []
        
        prereqs = []
        for pred in self.graph.predecessors(skill_id):
            edge_data = self.graph.get_edge_data(pred, skill_id)
            if edge_data and edge_data.get('relationship') == 'prerequisite':
                prereqs.append(pred)
        return prereqs
    
    def get_learning_path(self, current_skills: List[str], target_skill: str) -> List[str]:
        """Find optimal learning path from current skills to target skill"""
        if target_skill not in self.graph:
            return []
        
        # Find shortest path using topological sort
        try:
            # Get all skills needed for target
            all_prereqs = set()
            to_visit = [target_skill]
            
            while to_visit:
                current = to_visit.pop(0)
                if current not in all_prereqs:
                    all_prereqs.add(current)
                    prereqs = self.get_prerequisites(current)
                    to_visit.extend(prereqs)
            
            # Remove skills user already has
            needed_skills = all_prereqs - set(current_skills)
            
            # Sort by difficulty and prerequisites
            sorted_skills = []
            remaining = set(needed_skills)
            
            while remaining:
                # Find skills with no unmet prerequisites
                ready_skills = []
                for skill in remaining:
                    prereqs = self.get_prerequisites(skill)
                    if all(prereq not in remaining for prereq in prereqs):
                        ready_skills.append(skill)
                
                if not ready_skills:
                    # If no skills are ready, add remaining in difficulty order
                    ready_skills = list(remaining)
                
                # Sort by difficulty
                ready_skills.sort(key=lambda s: self.skills[s].difficulty_level)
                sorted_skills.extend(ready_skills)
                remaining -= set(ready_skills)
            
            return sorted_skills
            
        except Exception as e:
            print(f"Error finding learning path: {e}")
            return []
    
    def get_skill_gaps(self, current_skills: List[str], target_role: str) -> Dict[str, List[str]]:
        """Identify skill gaps for a target role"""
        # This would typically use a mapping of roles to required skills
        # For now, return a simple example
        role_skills = {
            'data_scientist': ['python', 'statistics', 'machine_learning', 'sql', 'pandas'],
            'ml_engineer': ['python', 'machine_learning', 'deep_learning', 'mlops', 'docker'],
            'backend_developer': ['python', 'sql', 'api_design', 'databases', 'git']
        }
        
        required_skills = role_skills.get(target_role, [])
        missing_skills = [skill for skill in required_skills if skill not in current_skills]
        
        return {
            'missing_skills': missing_skills,
            'learning_paths': {skill: self.get_learning_path(current_skills, skill) for skill in missing_skills}
        }
