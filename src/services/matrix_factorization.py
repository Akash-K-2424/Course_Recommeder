from typing import List, Dict, Tuple, Optional
import numpy as np
from collections import defaultdict
from sklearn.decomposition import NMF
from sklearn.preprocessing import StandardScaler
from ..models.course import Course
from ..models.recommendation import Recommendation, RecommendationType
from ..models.user import UserProfile

class MatrixFactorizationFiltering:
    """Matrix factorization-based collaborative filtering using NMF"""
    
    def __init__(self, n_components: int = 10, random_state: int = 42):
        self.n_components = n_components
        self.random_state = random_state
        self.nmf_model = NMF(n_components=n_components, random_state=random_state)
        self.scaler = StandardScaler()
        
        # User and course mappings
        self.user_to_idx: Dict[str, int] = {}
        self.idx_to_user: Dict[int, str] = {}
        self.course_to_idx: Dict[str, int] = {}
        self.idx_to_course: Dict[int, str] = {}
        
        # Matrices
        self.user_course_matrix: Optional[np.ndarray] = None
        self.user_factors: Optional[np.ndarray] = None
        self.course_factors: Optional[np.ndarray] = None
        
        # Course features for cold start
        self.course_features: Dict[str, np.ndarray] = {}
        
    def fit(self, courses: List[Course], user_histories: List[List[str]]):
        """Fit the matrix factorization model"""
        if not courses or not user_histories:
            return
        
        # Create mappings
        self._create_mappings(courses, user_histories)
        
        # Build user-course interaction matrix
        self._build_interaction_matrix(courses, user_histories)
        
        # Extract course features for cold start
        self._extract_course_features(courses)
        
        # Fit NMF model
        if self.user_course_matrix is not None and self.user_course_matrix.shape[0] > 0:
            try:
                # Apply non-negative matrix factorization
                self.user_factors = self.nmf_model.fit_transform(self.user_course_matrix)
                self.course_factors = self.nmf_model.components_.T
            except Exception as e:
                print(f"Matrix factorization failed: {e}")
                # Fallback to simple collaborative filtering
                self._fallback_collaborative_filtering(courses, user_histories)
    
    def _create_mappings(self, courses: List[Course], user_histories: List[List[str]]):
        """Create user and course ID mappings"""
        # Create course mappings
        for i, course in enumerate(courses):
            self.course_to_idx[course.course_id] = i
            self.idx_to_course[i] = course.course_id
        
        # Create user mappings
        user_ids = set()
        for history in user_histories:
            # Generate user IDs from histories (in real system, these would be actual user IDs)
            user_id = f"user_{hash(tuple(sorted(history))) % 10000}"
            user_ids.add(user_id)
        
        for i, user_id in enumerate(sorted(user_ids)):
            self.user_to_idx[user_id] = i
            self.idx_to_user[i] = user_id
    
    def _build_interaction_matrix(self, courses: List[Course], user_histories: List[List[str]]):
        """Build user-course interaction matrix"""
        n_users = len(self.user_to_idx)
        n_courses = len(self.course_to_idx)
        
        if n_users == 0 or n_courses == 0:
            return
        
        # Initialize matrix with zeros
        self.user_course_matrix = np.zeros((n_users, n_courses))
        
        # Fill matrix with interaction data
        for history in user_histories:
            user_id = f"user_{hash(tuple(sorted(history))) % 10000}"
            if user_id in self.user_to_idx:
                user_idx = self.user_to_idx[user_id]
                
                for course_id in history:
                    if course_id in self.course_to_idx:
                        course_idx = self.course_to_idx[course_id]
                        # Use course rating as interaction strength
                        course = next((c for c in courses if c.course_id == course_id), None)
                        if course:
                            # Normalize rating to 0-1 scale
                            interaction_strength = course.rating / 5.0 if course.rating > 0 else 0.5
                            self.user_course_matrix[user_idx, course_idx] = interaction_strength
                        else:
                            self.user_course_matrix[user_idx, course_idx] = 0.5  # Default interaction
    
    def _extract_course_features(self, courses: List[Course]):
        """Extract features for each course for cold start recommendations"""
        for course in courses:
            features = []
            
            # Rating (normalized)
            features.append(course.rating / 5.0 if course.rating > 0 else 0.5)
            
            # Review count (log-normalized)
            features.append(np.log1p(course.num_reviews) / 10.0)
            
            # Duration (normalized)
            features.append(min(course.duration_hours / 100.0, 1.0))
            
            # Price (normalized)
            features.append(min(course.price / 200.0, 1.0))
            
            # Difficulty (encoded)
            difficulty_map = {'beginner': 0.33, 'intermediate': 0.66, 'advanced': 1.0}
            features.append(difficulty_map.get(course.difficulty.value, 0.5))
            
            # Platform (encoded)
            platform_map = {'coursera': 0.2, 'udemy': 0.4, 'nptel': 0.6, 'edx': 0.8, 'kaggle': 1.0}
            features.append(platform_map.get(course.platform.value, 0.5))
            
            # Skills count
            features.append(min(len(course.skills_taught) / 10.0, 1.0))
            
            self.course_features[course.course_id] = np.array(features)
    
    def _fallback_collaborative_filtering(self, courses: List[Course], user_histories: List[List[str]]):
        """Fallback to simple collaborative filtering if NMF fails"""
        # Simple item-based collaborative filtering
        self.co_counts = defaultdict(lambda: defaultdict(int))
        self.item_counts = defaultdict(int)
        
        for history in user_histories:
            unique = sorted(set(history))
            for i, a in enumerate(unique):
                self.item_counts[a] += 1
                for b in unique[i+1:]:
                    self.co_counts[a][b] += 1
                    self.co_counts[b][a] += 1
    
    def recommend(self, profile: UserProfile, courses: List[Course], top_k: int = 10) -> List[Recommendation]:
        """Generate matrix factorization recommendations"""
        if not courses:
            return []
        
        recommendations = []
        
        # Check if we have a trained model
        if self.user_factors is not None and self.course_factors is not None:
            # Use matrix factorization
            recommendations = self._recommend_with_mf(profile, courses, top_k)
        else:
            # Use fallback collaborative filtering
            recommendations = self._recommend_with_fallback(profile, courses, top_k)
        
        return recommendations
    
    def _recommend_with_mf(self, profile: UserProfile, courses: List[Course], top_k: int) -> List[Recommendation]:
        """Generate recommendations using matrix factorization"""
        recommendations = []
        
        # Create user profile vector
        user_vector = self._create_user_profile_vector(profile, courses)
        
        # Predict ratings for all courses
        course_scores = {}
        for course in courses:
            if course.course_id in self.course_to_idx:
                course_idx = self.course_to_idx[course.course_id]
                
                # Predict rating using learned factors
                predicted_rating = np.dot(user_vector, self.course_factors[course_idx])
                
                # Adjust for course features (cold start)
                cold_start_adjustment = self._calculate_cold_start_adjustment(course)
                
                final_score = predicted_rating * cold_start_adjustment
                course_scores[course.course_id] = final_score
        
        # Convert to recommendations
        for course_id, score in sorted(course_scores.items(), key=lambda x: x[1], reverse=True)[:top_k]:
            if score > 0:
                recommendations.append(Recommendation(
                    course_id=course_id,
                    score=float(score),
                    reason=f"Matrix factorization prediction (score: {score:.3f})",
                    recommendation_type=RecommendationType.COLLABORATIVE,
                    confidence=float(min(score, 1.0))
                ))
        
        return recommendations
    
    def _create_user_profile_vector(self, profile: UserProfile, courses: List[Course]) -> np.ndarray:
        """Create user profile vector for matrix factorization"""
        # Initialize user vector
        user_vector = np.zeros(self.n_components)
        
        # If user has completed courses, use their history
        if profile.completed_courses:
            # Find similar users based on completed courses
            similar_users = self._find_similar_users(profile.completed_courses)
            
            if similar_users:
                # Average the factors of similar users
                for user_idx in similar_users:
                    user_vector += self.user_factors[user_idx]
                user_vector /= len(similar_users)
            else:
                # Cold start: use course features
                user_vector = self._cold_start_user_vector(profile, courses)
        else:
            # Cold start: use course features
            user_vector = self._cold_start_user_vector(profile, courses)
        
        return user_vector
    
    def _find_similar_users(self, completed_courses: List[str]) -> List[int]:
        """Find users with similar course histories"""
        similar_users = []
        
        for user_idx in range(len(self.user_factors)):
            user_courses = []
            for course_idx in range(len(self.course_to_idx)):
                if self.user_course_matrix[user_idx, course_idx] > 0:
                    course_id = self.idx_to_course[course_idx]
                    user_courses.append(course_id)
            
            # Calculate similarity based on course overlap
            overlap = len(set(completed_courses).intersection(set(user_courses)))
            if overlap > 0:
                similarity = overlap / len(set(completed_courses).union(set(user_courses)))
                if similarity > 0.1:  # Threshold for similarity
                    similar_users.append(user_idx)
        
        return similar_users[:5]  # Limit to top 5 similar users
    
    def _cold_start_user_vector(self, profile: UserProfile, courses: List[Course]) -> np.ndarray:
        """Create user vector for cold start using course features"""
        user_vector = np.zeros(self.n_components)
        
        # Use preferred platforms and skills to infer preferences
        platform_preferences = {}
        skill_preferences = {}
        
        # Analyze preferred platforms
        for platform in profile.preferred_platforms:
            platform_preferences[platform] = 1.0
        
        # Analyze learning goals as skill preferences
        for goal in profile.learning_goals:
            skill_preferences[goal] = 1.0
        
        # Find courses that match preferences
        matching_courses = []
        for course in courses:
            score = 0.0
            
            # Platform match
            if course.platform.value in platform_preferences:
                score += 0.3
            
            # Skill match
            for skill in course.skills_taught:
                if skill in skill_preferences:
                    score += 0.2
            
            if score > 0:
                matching_courses.append((course, score))
        
        # Use top matching courses to create user vector
        if matching_courses:
            matching_courses.sort(key=lambda x: x[1], reverse=True)
            top_courses = matching_courses[:3]  # Use top 3 matching courses
            
            for course, score in top_courses:
                if course.course_id in self.course_to_idx:
                    course_idx = self.course_to_idx[course.course_id]
                    user_vector += self.course_factors[course_idx] * score
            
            # Normalize
            if len(top_courses) > 0:
                user_vector /= len(top_courses)
        
        return user_vector
    
    def _calculate_cold_start_adjustment(self, course: Course) -> float:
        """Calculate cold start adjustment for courses"""
        if course.course_id not in self.course_features:
            return 0.5  # Default adjustment
        
        features = self.course_features[course.course_id]
        
        # Weight features for cold start
        weights = np.array([0.3, 0.2, 0.1, 0.1, 0.1, 0.1, 0.1])  # Rating, reviews, duration, price, difficulty, platform, skills
        
        adjustment = np.dot(features, weights)
        return max(0.1, min(1.0, adjustment))  # Clamp between 0.1 and 1.0
    
    def _recommend_with_fallback(self, profile: UserProfile, courses: List[Course], top_k: int) -> List[Recommendation]:
        """Fallback collaborative filtering recommendations"""
        recommendations = []
        
        # Use completed courses for recommendations
        completed_courses = profile.completed_courses
        if not completed_courses:
            return []
        
        # Calculate scores using co-occurrence
        scores = defaultdict(float)
        for course_id in completed_courses:
            for other_course_id, count in self.co_counts.get(course_id, {}).items():
                if other_course_id not in completed_courses:
                    denom = (self.item_counts[course_id] * self.item_counts[other_course_id]) ** 0.5 or 1.0
                    scores[other_course_id] += count / denom
        
        # Convert to recommendations
        for course_id, score in sorted(scores.items(), key=lambda x: x[1], reverse=True)[:top_k]:
            recommendations.append(Recommendation(
                course_id=course_id,
                score=float(score),
                reason=f"Collaborative filtering fallback (score: {score:.3f})",
                recommendation_type=RecommendationType.COLLABORATIVE,
                confidence=float(min(score, 1.0))
            ))
        
        return recommendations
