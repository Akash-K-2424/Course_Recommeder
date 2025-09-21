from typing import List, Dict, Set, Tuple
import networkx as nx
import numpy as np
from collections import defaultdict
from ..models.course import Course
from ..models.recommendation import Recommendation, RecommendationType
from ..models.user import UserProfile
from ..models.skill import SkillGraph

class GraphBasedFiltering:
    """Graph-based recommender using skill prerequisites and course relationships"""
    
    def __init__(self):
        self.skill_graph = SkillGraph()
        self.course_graph = nx.DiGraph()
        self.skill_course_map: Dict[str, List[str]] = defaultdict(list)
        self.course_skill_map: Dict[str, List[str]] = defaultdict(list)
        self._bootstrap_skill_graph()
    
    def _bootstrap_skill_graph(self):
        """Initialize the skill graph with basic relationships"""
        # Define skill relationships for different career paths
        skill_relationships = {
            'data_scientist': {
                'python': ['pandas', 'numpy', 'matplotlib', 'scikit-learn'],
                'statistics': ['probability', 'linear_algebra'],
                'pandas': ['data_analysis', 'data_cleaning'],
                'numpy': ['numerical_computing'],
                'matplotlib': ['data_visualization'],
                'scikit-learn': ['machine_learning'],
                'machine_learning': ['deep_learning', 'nlp'],
                'sql': ['database_querying'],
                'probability': ['bayesian_statistics']
            },
            'ml_engineer': {
                'python': ['pandas', 'numpy', 'tensorflow', 'pytorch'],
                'machine_learning': ['deep_learning', 'neural_networks'],
                'deep_learning': ['computer_vision', 'nlp'],
                'tensorflow': ['model_deployment'],
                'pytorch': ['model_training'],
                'docker': ['containerization'],
                'kubernetes': ['orchestration']
            },
            'backend_developer': {
                'python': ['django', 'flask', 'fastapi'],
                'javascript': ['nodejs', 'express'],
                'sql': ['database_design'],
                'api_design': ['rest_api', 'graphql'],
                'docker': ['containerization'],
                'git': ['version_control']
            }
        }
        
        # Add skills and relationships to the graph
        for role, relationships in skill_relationships.items():
            for skill, prerequisites in relationships.items():
                if skill not in self.skill_graph.skills:
                    from ..models.skill import Skill, SkillCategory
                    category = self._get_skill_category(skill)
                    self.skill_graph.add_skill(Skill(
                        skill_id=skill,
                        name=skill.replace('_', ' ').title(),
                        category=category,
                        description=f"Skill for {role}",
                        difficulty_level=self._get_skill_difficulty(skill),
                        prerequisites=[],
                        related_skills=prerequisites,
                        job_roles=[role]
                    ))
                
                # Add prerequisite relationships
                for prereq in prerequisites:
                    if prereq not in self.skill_graph.skills:
                        category = self._get_skill_category(prereq)
                        self.skill_graph.add_skill(Skill(
                            skill_id=prereq,
                            name=prereq.replace('_', ' ').title(),
                            category=category,
                            description=f"Prerequisite skill",
                            difficulty_level=self._get_skill_difficulty(prereq),
                            prerequisites=[],
                            related_skills=[],
                            job_roles=[role]
                        ))
                    
                    # Add edge from prerequisite to skill
                    self.skill_graph.add_skill_relationship(prereq, skill, "prerequisite")
    
    def _get_skill_category(self, skill: str):
        """Determine skill category based on skill name"""
        from ..models.skill import SkillCategory
        
        skill_lower = skill.lower()
        if any(prog in skill_lower for prog in ['python', 'java', 'javascript', 'sql', 'html', 'css']):
            return SkillCategory.PROGRAMMING
        elif any(ds in skill_lower for ds in ['pandas', 'numpy', 'matplotlib', 'data_analysis']):
            return SkillCategory.DATA_SCIENCE
        elif any(ml in skill_lower for ml in ['machine_learning', 'deep_learning', 'neural_networks']):
            return SkillCategory.MACHINE_LEARNING
        elif any(web in skill_lower for web in ['html', 'css', 'javascript', 'react', 'angular']):
            return SkillCategory.WEB_DEVELOPMENT
        elif any(cloud in skill_lower for cloud in ['aws', 'azure', 'gcp', 'docker', 'kubernetes']):
            return SkillCategory.CLOUD_COMPUTING
        elif any(db in skill_lower for db in ['sql', 'mongodb', 'postgresql', 'mysql']):
            return SkillCategory.DATABASE
        elif any(math in skill_lower for math in ['statistics', 'probability', 'linear_algebra', 'calculus']):
            return SkillCategory.MATHEMATICS
        else:
            return SkillCategory.PROGRAMMING
    
    def _get_skill_difficulty(self, skill: str) -> int:
        """Determine skill difficulty level (1-5)"""
        skill_lower = skill.lower()
        
        # Beginner skills
        if any(basic in skill_lower for basic in ['python', 'html', 'css', 'sql', 'git']):
            return 1
        # Intermediate skills
        elif any(inter in skill_lower for inter in ['pandas', 'numpy', 'django', 'flask', 'statistics']):
            return 2
        # Advanced skills
        elif any(adv in skill_lower for adv in ['machine_learning', 'deep_learning', 'tensorflow', 'pytorch']):
            return 3
        # Expert skills
        elif any(expert in skill_lower for expert in ['kubernetes', 'microservices', 'mlops']):
            return 4
        else:
            return 2
    
    def fit(self, courses: List[Course], user_histories: List[List[str]] = None):
        """Build course-skill relationships and course graph"""
        # Build skill-course mappings
        for course in courses:
            self.course_skill_map[course.course_id] = course.skills_taught
            for skill in course.skills_taught:
                self.skill_course_map[skill].append(course.course_id)
        
        # Build course graph based on skill relationships
        self._build_course_graph(courses)
    
    def _build_course_graph(self, courses: List[Course]):
        """Build a graph of course relationships based on skills"""
        self.course_graph.clear()
        
        # Add nodes for all courses
        for course in courses:
            self.course_graph.add_node(course.course_id, **{
                'title': course.title,
                'difficulty': course.difficulty.value,
                'skills': course.skills_taught,
                'rating': course.rating,
                'platform': course.platform.value
            })
        
        # Add edges based on skill prerequisites
        for course1 in courses:
            for course2 in courses:
                if course1.course_id != course2.course_id:
                    # Check if course1 teaches prerequisites for course2
                    prerequisites_taught = self._get_prerequisites_taught(course1.skills_taught, course2.skills_taught)
                    if prerequisites_taught:
                        self.course_graph.add_edge(
                            course1.course_id, 
                            course2.course_id,
                            weight=len(prerequisites_taught),
                            prerequisites=prerequisites_taught
                        )
    
    def _get_prerequisites_taught(self, skills1: List[str], skills2: List[str]) -> List[str]:
        """Find skills in skills1 that are prerequisites for skills2"""
        prerequisites = []
        for skill2 in skills2:
            prereqs = self.skill_graph.get_prerequisites(skill2)
            for prereq in prereqs:
                if prereq in skills1:
                    prerequisites.append(prereq)
        return prerequisites
    
    def recommend(self, profile: UserProfile, courses: List[Course], top_k: int = 10) -> List[Recommendation]:
        """Generate graph-based recommendations"""
        if not courses:
            return []
        
        recommendations = []
        current_skills = set(profile.current_skills)
        target_skills = self._get_target_skills(profile.target_role)
        
        for course in courses:
            # Calculate multiple graph-based scores
            prerequisite_score = self._calculate_prerequisite_score(course, current_skills)
            skill_gap_score = self._calculate_skill_gap_score(course, target_skills, current_skills)
            learning_path_score = self._calculate_learning_path_score(course, profile)
            difficulty_progression_score = self._calculate_difficulty_progression_score(course, profile)
            
            # Combine scores
            total_score = (
                0.3 * prerequisite_score +
                0.3 * skill_gap_score +
                0.2 * learning_path_score +
                0.2 * difficulty_progression_score
            )
            
            if total_score > 0:
                recommendations.append(Recommendation(
                    course_id=course.course_id,
                    score=float(total_score),
                    reason=f"Graph-based recommendation (prereq: {prerequisite_score:.3f}, gap: {skill_gap_score:.3f})",
                    recommendation_type=RecommendationType.GRAPH_BASED,
                    confidence=float(total_score)
                ))
        
        # Sort by score and return top_k
        recommendations.sort(key=lambda x: x.score, reverse=True)
        return recommendations[:top_k]
    
    def _get_target_skills(self, target_role: str) -> Set[str]:
        """Get target skills for a given role"""
        target_skills = set()
        for skill_id, skill in self.skill_graph.skills.items():
            if target_role in skill.job_roles:
                target_skills.add(skill_id)
        return target_skills
    
    def _calculate_prerequisite_score(self, course: Course, current_skills: Set[str]) -> float:
        """Calculate score based on prerequisite satisfaction"""
        course_skills = set(course.skills_taught)
        
        # Check how many prerequisites this course satisfies
        satisfied_prereqs = 0
        total_prereqs = 0
        
        for skill in course_skills:
            prereqs = self.skill_graph.get_prerequisites(skill)
            total_prereqs += len(prereqs)
            for prereq in prereqs:
                if prereq in current_skills:
                    satisfied_prereqs += 1
        
        if total_prereqs == 0:
            return 1.0  # No prerequisites, good for beginners
        
        return satisfied_prereqs / total_prereqs
    
    def _calculate_skill_gap_score(self, course: Course, target_skills: Set[str], current_skills: Set[str]) -> float:
        """Calculate score based on skill gap reduction"""
        course_skills = set(course.skills_taught)
        
        # Skills this course teaches that are needed for target role
        relevant_skills = course_skills.intersection(target_skills)
        
        # Skills this course teaches that user doesn't have
        new_skills = course_skills - current_skills
        
        # Score based on relevance and novelty
        relevance_score = len(relevant_skills) / len(target_skills) if target_skills else 0
        novelty_score = len(new_skills) / len(course_skills) if course_skills else 0
        
        return 0.7 * relevance_score + 0.3 * novelty_score
    
    def _calculate_learning_path_score(self, course: Course, profile: UserProfile) -> float:
        """Calculate score based on optimal learning path"""
        # Use the skill graph to find optimal path
        target_skills = self._get_target_skills(profile.target_role)
        if not target_skills:
            return 0.0
        
        # Find the most important missing skill
        current_skills = set(profile.current_skills)
        missing_skills = target_skills - current_skills
        
        if not missing_skills:
            return 0.0  # User has all target skills
        
        # Find skill with shortest learning path
        best_score = 0.0
        for target_skill in missing_skills:
            path = self.skill_graph.get_learning_path(list(current_skills), target_skill)
            if path and course.skills_taught:
                # Check if this course teaches skills in the optimal path
                path_skills = set(path)
                course_skills = set(course.skills_taught)
                overlap = len(path_skills.intersection(course_skills))
                score = overlap / len(path) if path else 0
                best_score = max(best_score, score)
        
        return best_score
    
    def _calculate_difficulty_progression_score(self, course: Course, profile: UserProfile) -> float:
        """Calculate score based on appropriate difficulty progression"""
        experience_level = profile.experience_level.lower()
        course_difficulty = course.difficulty.value.lower()
        
        # Define appropriate difficulty progression
        difficulty_mapping = {
            'beginner': ['beginner'],
            'intermediate': ['beginner', 'intermediate'],
            'advanced': ['beginner', 'intermediate', 'advanced']
        }
        
        appropriate_difficulties = difficulty_mapping.get(experience_level, ['beginner'])
        
        if course_difficulty in appropriate_difficulties:
            return 1.0
        else:
            return 0.3  # Still recommend but with lower score
