from typing import List, Dict, Tuple
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import StandardScaler
from ..models.course import Course
from ..models.recommendation import Recommendation, RecommendationType
from ..models.user import UserProfile

class HybridFiltering:
    """Hybrid recommender combining content-based, collaborative, and demographic filtering"""
    
    def __init__(self, content_weight: float = 0.4, collab_weight: float = 0.3, demographic_weight: float = 0.3):
        self.content_weight = content_weight
        self.collab_weight = collab_weight
        self.demographic_weight = demographic_weight
        
        # Content-based components
        self.vectorizer = TfidfVectorizer(stop_words='english', max_features=5000)
        self.course_matrix = None
        self.course_ids: List[str] = []
        
        # Demographic filtering components
        self.difficulty_preferences = {}
        self.platform_preferences = {}
        self.price_preferences = {}
        
        # Feature scaler for normalization
        self.scaler = StandardScaler()
        
    def fit(self, courses: List[Course], user_histories: List[List[str]] = None):
        """Fit the hybrid model with courses and user histories"""
        # Fit content-based component
        corpus = [
            f"{c.title} {c.description} {' '.join(c.skills_taught)} {' '.join(c.tags)} {' '.join(c.syllabus)}"
            for c in courses
        ]
        if corpus:
            self.course_matrix = self.vectorizer.fit_transform(corpus)
            self.course_ids = [c.course_id for c in courses]
        
        # Learn demographic preferences from user histories
        if user_histories:
            self._learn_demographic_preferences(courses, user_histories)
    
    def _learn_demographic_preferences(self, courses: List[Course], user_histories: List[List[str]]):
        """Learn demographic preferences from user behavior patterns"""
        course_by_id = {c.course_id: c for c in courses}
        
        # Analyze difficulty preferences
        difficulty_counts = {}
        platform_counts = {}
        price_ranges = []
        
        for history in user_histories:
            for course_id in history:
                course = course_by_id.get(course_id)
                if course:
                    # Difficulty preference
                    diff = course.difficulty.value
                    difficulty_counts[diff] = difficulty_counts.get(diff, 0) + 1
                    
                    # Platform preference
                    platform = course.platform.value
                    platform_counts[platform] = platform_counts.get(platform, 0) + 1
                    
                    # Price preference
                    price_ranges.append(course.price)
        
        # Normalize preferences
        total_difficulty = sum(difficulty_counts.values())
        total_platform = sum(platform_counts.values())
        
        self.difficulty_preferences = {
            diff: count / total_difficulty if total_difficulty > 0 else 0.33
            for diff, count in difficulty_counts.items()
        }
        
        self.platform_preferences = {
            platform: count / total_platform if total_platform > 0 else 0.25
            for platform, count in platform_counts.items()
        }
        
        # Price preference (median price)
        if price_ranges:
            self.price_preferences['median'] = np.median(price_ranges)
            self.price_preferences['std'] = np.std(price_ranges)
        else:
            self.price_preferences['median'] = 50.0
            self.price_preferences['std'] = 25.0
    
    def recommend(self, profile: UserProfile, courses: List[Course], top_k: int = 10) -> List[Recommendation]:
        """Generate hybrid recommendations"""
        if not courses:
            return []
        
        recommendations = []
        
        for course in courses:
            # Content-based score
            content_score = self._calculate_content_score(profile, course)
            
            # Demographic score
            demographic_score = self._calculate_demographic_score(course)
            
            # Combined score
            total_score = (
                self.content_weight * content_score +
                self.demographic_weight * demographic_score
            )
            
            if total_score > 0:
                recommendations.append(Recommendation(
                    course_id=course.course_id,
                    score=float(total_score),
                    reason=f"Hybrid recommendation (content: {content_score:.3f}, demographic: {demographic_score:.3f})",
                    recommendation_type=RecommendationType.HYBRID,
                    confidence=float(total_score)
                ))
        
        # Sort by score and return top_k
        recommendations.sort(key=lambda x: x.score, reverse=True)
        return recommendations[:top_k]
    
    def _calculate_content_score(self, profile: UserProfile, course: Course) -> float:
        """Calculate content-based similarity score"""
        if self.course_matrix is None:
            return 0.0
        
        try:
            # Build user profile document
            user_doc = ' '.join(
                profile.current_skills + 
                [profile.target_role] + 
                profile.learning_goals
            )
            user_vec = self.vectorizer.transform([user_doc])
            
            # Find course index
            course_idx = self.course_ids.index(course.course_id)
            course_vec = self.course_matrix[course_idx]
            
            # Calculate cosine similarity
            similarity = cosine_similarity(user_vec, course_vec)[0][0]
            return float(similarity)
        except (ValueError, IndexError):
            return 0.0
    
    def _calculate_demographic_score(self, course: Course) -> float:
        """Calculate demographic-based score"""
        score = 0.0
        
        # Difficulty preference
        difficulty_pref = self.difficulty_preferences.get(course.difficulty.value, 0.33)
        score += difficulty_pref * 0.4
        
        # Platform preference
        platform_pref = self.platform_preferences.get(course.platform.value, 0.25)
        score += platform_pref * 0.3
        
        # Price preference (prefer courses close to median price)
        if self.price_preferences:
            median_price = self.price_preferences['median']
            price_std = self.price_preferences['std']
            price_diff = abs(course.price - median_price)
            price_score = max(0, 1 - (price_diff / (price_std * 2)))
            score += price_score * 0.3
        
        return score
