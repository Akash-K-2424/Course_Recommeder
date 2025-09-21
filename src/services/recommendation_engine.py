from typing import List, Dict, Optional
import numpy as np
from ..models.user import UserProfile
from ..models.course import Course
from ..models.recommendation import Recommendation, RecommendationType, LearningPath
from .content_based_filtering import ContentBasedFiltering
from .collaborative_filtering import CollaborativeFiltering
from .hybrid_filtering import HybridFiltering
from .graph_based_filtering import GraphBasedFiltering
from .popularity_filtering import PopularityFiltering
from .matrix_factorization import MatrixFactorizationFiltering
from .skill_graph_service import SkillGraphService

class RecommendationEngine:
    """Advanced recommendation engine with multiple approaches and ensemble methods."""

    def __init__(self, 
                 use_content_based: bool = True,
                 use_collaborative: bool = True,
                 use_hybrid: bool = True,
                 use_graph_based: bool = True,
                 use_popularity: bool = True,
                 use_matrix_factorization: bool = True):
        
        # Initialize recommendation approaches
        self.content = ContentBasedFiltering() if use_content_based else None
        self.collab = CollaborativeFiltering() if use_collaborative else None
        self.hybrid = HybridFiltering() if use_hybrid else None
        self.graph_based = GraphBasedFiltering() if use_graph_based else None
        self.popularity = PopularityFiltering() if use_popularity else None
        self.matrix_factorization = MatrixFactorizationFiltering() if use_matrix_factorization else None
        
        # Skill graph service
        self.graph = SkillGraphService()
        
        # Ensemble weights (can be tuned)
        self.weights = {
            'content_based': 0.25,
            'collaborative': 0.20,
            'hybrid': 0.20,
            'graph_based': 0.15,
            'popularity': 0.10,
            'matrix_factorization': 0.10
        }

    def fit(self, courses: List[Course], user_histories: List[List[str]]):
        """Fit all recommendation models"""
        if self.content:
            self.content.fit(courses)
        if self.collab:
            self.collab.fit(user_histories)
        if self.hybrid:
            self.hybrid.fit(courses, user_histories)
        if self.graph_based:
            self.graph_based.fit(courses, user_histories)
        if self.popularity:
            self.popularity.fit(courses, user_histories)
        if self.matrix_factorization:
            self.matrix_factorization.fit(courses, user_histories)

    def recommend_courses(self, profile: UserProfile, courses: List[Course], top_k: int = 10) -> List[Recommendation]:
        """Generate recommendations using ensemble of multiple approaches"""
        all_recommendations = []
        
        # Get recommendations from each approach
        if self.content:
            content_recs = self.content.recommend(profile.to_dict(), courses, top_k=top_k*2)
            all_recommendations.extend(content_recs)
        
        if self.collab:
            collab_recs = self.collab.recommend(profile.completed_courses, top_k=top_k*2)
            all_recommendations.extend(collab_recs)
        
        if self.hybrid:
            hybrid_recs = self.hybrid.recommend(profile, courses, top_k=top_k*2)
            all_recommendations.extend(hybrid_recs)
        
        if self.graph_based:
            graph_recs = self.graph_based.recommend(profile, courses, top_k=top_k*2)
            all_recommendations.extend(graph_recs)
        
        if self.popularity:
            popularity_recs = self.popularity.recommend(profile, courses, top_k=top_k*2)
            all_recommendations.extend(popularity_recs)
        
        if self.matrix_factorization:
            mf_recs = self.matrix_factorization.recommend(profile, courses, top_k=top_k*2)
            all_recommendations.extend(mf_recs)
        
        # Ensemble scoring
        ensemble_recs = self._ensemble_scoring(all_recommendations, courses)
        
        # Sort by ensemble score and return top_k
        ensemble_recs.sort(key=lambda r: r.score, reverse=True)
        return ensemble_recs[:top_k]
    
    def _ensemble_scoring(self, recommendations: List[Recommendation], courses: List[Course]) -> List[Recommendation]:
        """Combine recommendations using ensemble scoring"""
        course_scores = {}
        course_reasons = {}
        course_types = {}
        course_confidences = {}
        
        # Aggregate scores by course
        for rec in recommendations:
            course_id = rec.course_id
            rec_type = rec.recommendation_type.value
            
            # Apply weights based on recommendation type
            weight = self.weights.get(rec_type, 0.1)
            weighted_score = rec.score * weight
            
            if course_id not in course_scores:
                course_scores[course_id] = 0.0
                course_reasons[course_id] = []
                course_types[course_id] = []
                course_confidences[course_id] = []
            
            course_scores[course_id] += weighted_score
            course_reasons[course_id].append(rec.reason)
            course_types[course_id].append(rec_type)
            course_confidences[course_id].append(rec.confidence)
        
        # Create ensemble recommendations
        ensemble_recs = []
        for course_id, total_score in course_scores.items():
            if total_score > 0:
                # Combine reasons
                combined_reason = f"Ensemble recommendation (score: {total_score:.3f}) - " + "; ".join(set(course_reasons[course_id][:2]))
                
                # Average confidence
                avg_confidence = np.mean(course_confidences[course_id])
                
                # Determine primary recommendation type
                primary_type = max(set(course_types[course_id]), key=course_types[course_id].count)
                
                ensemble_recs.append(Recommendation(
                    course_id=course_id,
                    score=float(total_score),
                    reason=combined_reason,
                    recommendation_type=RecommendationType(primary_type),
                    confidence=float(avg_confidence)
                ))
        
        return ensemble_recs

    def build_learning_path(self, profile: UserProfile, courses: List[Course], top_k: int = 10) -> LearningPath:
        recs = self.recommend_courses(profile, courses, top_k)
        # Simple 3-step path: foundations, core, advanced
        path = LearningPath(user_id=profile.user_id, target_role=profile.target_role, path_id=f"path_{profile.user_id}")
        step_sizes = [min(3, len(recs)), min(3, max(0, len(recs)-3)), max(0, len(recs)-6)]
        idx = 0
        names = ["Foundations", "Core", "Advanced"]
        for si, name in enumerate(names):
            take = step_sizes[si]
            if take <= 0:
                continue
            step_recs = recs[idx:idx+take]
            idx += take
            skills = list({s for r in step_recs for course in courses if course.course_id == r.course_id for s in course.skills_taught})
            path.add_step(step_name=name, courses=step_recs, skills_learned=skills, estimated_weeks=4)
        return path

    def analyze_skill_gaps(self, profile: UserProfile) -> Dict:
        return self.graph.get_skill_gaps(profile.current_skills, profile.target_role)
