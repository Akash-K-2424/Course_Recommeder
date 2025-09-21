from typing import List, Dict, Tuple
import numpy as np
from collections import defaultdict, Counter
from ..models.course import Course
from ..models.recommendation import Recommendation, RecommendationType
from ..models.user import UserProfile

class PopularityFiltering:
    """Popularity-based recommender using course ratings, reviews, and trending patterns"""
    
    def __init__(self):
        self.course_popularity_scores: Dict[str, float] = {}
        self.platform_popularity: Dict[str, float] = {}
        self.difficulty_popularity: Dict[str, float] = {}
        self.category_popularity: Dict[str, float] = {}
        self.trending_skills: List[str] = []
        
    def fit(self, courses: List[Course], user_histories: List[List[str]] = None):
        """Calculate popularity scores from course data and user behavior"""
        if not courses:
            return
        
        # Calculate various popularity metrics
        self._calculate_rating_popularity(courses)
        self._calculate_platform_popularity(courses)
        self._calculate_difficulty_popularity(courses)
        self._calculate_category_popularity(courses)
        self._identify_trending_skills(courses, user_histories)
        
        # Combine metrics into overall popularity scores
        self._calculate_overall_popularity(courses)
    
    def _calculate_rating_popularity(self, courses: List[Course]):
        """Calculate popularity based on ratings and review counts"""
        ratings = [c.rating for c in courses if c.rating > 0]
        review_counts = [c.num_reviews for c in courses if c.num_reviews > 0]
        
        if not ratings:
            return
        
        # Normalize ratings (0-5 scale)
        avg_rating = np.mean(ratings)
        rating_std = np.std(ratings)
        
        # Normalize review counts (log scale to handle outliers)
        if review_counts:
            log_reviews = np.log1p(review_counts)
            avg_log_reviews = np.mean(log_reviews)
            review_std = np.std(log_reviews)
        
        for course in courses:
            # Rating component (normalized)
            rating_score = 0.0
            if course.rating > 0:
                rating_score = (course.rating - avg_rating) / (rating_std + 1e-8)
                rating_score = max(0, min(1, (rating_score + 2) / 4))  # Normalize to 0-1
            
            # Review count component (log-normalized)
            review_score = 0.0
            if course.num_reviews > 0 and review_counts:
                log_review = np.log1p(course.num_reviews)
                review_score = (log_review - avg_log_reviews) / (review_std + 1e-8)
                review_score = max(0, min(1, (review_score + 2) / 4))  # Normalize to 0-1
            
            # Store rating-based popularity
            self.course_popularity_scores[course.course_id] = {
                'rating_score': rating_score,
                'review_score': review_score,
                'combined_score': 0.6 * rating_score + 0.4 * review_score
            }
    
    def _calculate_platform_popularity(self, courses: List[Course]):
        """Calculate popularity by platform"""
        platform_stats = defaultdict(lambda: {'count': 0, 'avg_rating': 0, 'total_reviews': 0})
        
        for course in courses:
            platform = course.platform.value
            platform_stats[platform]['count'] += 1
            platform_stats[platform]['avg_rating'] += course.rating
            platform_stats[platform]['total_reviews'] += course.num_reviews
        
        # Calculate platform popularity scores
        total_courses = len(courses)
        for platform, stats in platform_stats.items():
            avg_rating = stats['avg_rating'] / stats['count'] if stats['count'] > 0 else 0
            review_density = stats['total_reviews'] / stats['count'] if stats['count'] > 0 else 0
            course_share = stats['count'] / total_courses
            
            # Combine metrics
            self.platform_popularity[platform] = (
                0.4 * (avg_rating / 5.0) +  # Normalized rating
                0.3 * min(1.0, review_density / 1000) +  # Review density (capped)
                0.3 * course_share  # Market share
            )
    
    def _calculate_difficulty_popularity(self, courses: List[Course]):
        """Calculate popularity by difficulty level"""
        difficulty_stats = defaultdict(lambda: {'count': 0, 'avg_rating': 0, 'total_reviews': 0})
        
        for course in courses:
            difficulty = course.difficulty.value
            difficulty_stats[difficulty]['count'] += 1
            difficulty_stats[difficulty]['avg_rating'] += course.rating
            difficulty_stats[difficulty]['total_reviews'] += course.num_reviews
        
        # Calculate difficulty popularity scores
        total_courses = len(courses)
        for difficulty, stats in difficulty_stats.items():
            avg_rating = stats['avg_rating'] / stats['count'] if stats['count'] > 0 else 0
            review_density = stats['total_reviews'] / stats['count'] if stats['count'] > 0 else 0
            course_share = stats['count'] / total_courses
            
            self.difficulty_popularity[difficulty] = (
                0.4 * (avg_rating / 5.0) +
                0.3 * min(1.0, review_density / 1000) +
                0.3 * course_share
            )
    
    def _calculate_category_popularity(self, courses: List[Course]):
        """Calculate popularity by skill categories"""
        category_stats = defaultdict(lambda: {'count': 0, 'avg_rating': 0, 'total_reviews': 0})
        
        for course in courses:
            # Extract categories from skills
            categories = self._extract_categories_from_skills(course.skills_taught)
            for category in categories:
                category_stats[category]['count'] += 1
                category_stats[category]['avg_rating'] += course.rating
                category_stats[category]['total_reviews'] += course.num_reviews
        
        # Calculate category popularity scores
        total_courses = len(courses)
        for category, stats in category_stats.items():
            avg_rating = stats['avg_rating'] / stats['count'] if stats['count'] > 0 else 0
            review_density = stats['total_reviews'] / stats['count'] if stats['count'] > 0 else 0
            course_share = stats['count'] / total_courses
            
            self.category_popularity[category] = (
                0.4 * (avg_rating / 5.0) +
                0.3 * min(1.0, review_density / 1000) +
                0.3 * course_share
            )
    
    def _extract_categories_from_skills(self, skills: List[str]) -> List[str]:
        """Extract skill categories from skill names"""
        categories = []
        skill_categories = {
            'programming': ['python', 'java', 'javascript', 'sql', 'html', 'css'],
            'data_science': ['pandas', 'numpy', 'matplotlib', 'seaborn', 'data_analysis'],
            'machine_learning': ['machine_learning', 'deep_learning', 'neural_networks', 'tensorflow', 'pytorch'],
            'web_development': ['html', 'css', 'javascript', 'react', 'angular', 'vue'],
            'cloud_computing': ['aws', 'azure', 'gcp', 'docker', 'kubernetes'],
            'database': ['sql', 'mongodb', 'postgresql', 'mysql', 'redis'],
            'statistics': ['statistics', 'probability', 'linear_algebra', 'calculus']
        }
        
        for skill in skills:
            skill_lower = skill.lower()
            for category, keywords in skill_categories.items():
                if any(keyword in skill_lower for keyword in keywords):
                    categories.append(category)
        
        return list(set(categories))  # Remove duplicates
    
    def _identify_trending_skills(self, courses: List[Course], user_histories: List[List[str]] = None):
        """Identify trending skills based on recent popularity"""
        skill_frequency = Counter()
        
        # Count skills from course descriptions and titles
        for course in courses:
            # Weight recent courses more heavily
            weight = 1.0
            if hasattr(course, 'created_at'):
                # Simple recency weighting (would need actual dates for real implementation)
                weight = 1.2
            
            for skill in course.skills_taught:
                skill_frequency[skill] += weight
        
        # Count skills from user behavior
        if user_histories:
            for history in user_histories:
                for course_id in history:
                    # Find course and count its skills
                    course = next((c for c in courses if c.course_id == course_id), None)
                    if course:
                        for skill in course.skills_taught:
                            skill_frequency[skill] += 0.5  # Lower weight for user behavior
        
        # Get top trending skills
        self.trending_skills = [skill for skill, count in skill_frequency.most_common(20)]
    
    def _calculate_overall_popularity(self, courses: List[Course]):
        """Calculate overall popularity scores for each course"""
        for course in courses:
            if course.course_id not in self.course_popularity_scores:
                self.course_popularity_scores[course.course_id] = {
                    'rating_score': 0.0,
                    'review_score': 0.0,
                    'combined_score': 0.0
                }
            
            # Get component scores
            rating_review_score = self.course_popularity_scores[course.course_id]['combined_score']
            platform_score = self.platform_popularity.get(course.platform.value, 0.5)
            difficulty_score = self.difficulty_popularity.get(course.difficulty.value, 0.5)
            
            # Calculate category score
            categories = self._extract_categories_from_skills(course.skills_taught)
            category_score = 0.0
            if categories:
                category_scores = [self.category_popularity.get(cat, 0.5) for cat in categories]
                category_score = np.mean(category_scores)
            else:
                category_score = 0.5
            
            # Calculate trending score
            trending_score = 0.0
            for skill in course.skills_taught:
                if skill in self.trending_skills:
                    # Higher score for skills that appear earlier in trending list
                    position = self.trending_skills.index(skill)
                    trending_score += (len(self.trending_skills) - position) / len(self.trending_skills)
            
            if course.skills_taught:
                trending_score /= len(course.skills_taught)
            
            # Combine all scores
            overall_score = (
                0.3 * rating_review_score +
                0.2 * platform_score +
                0.2 * difficulty_score +
                0.15 * category_score +
                0.15 * trending_score
            )
            
            self.course_popularity_scores[course.course_id]['overall_score'] = overall_score
    
    def recommend(self, profile: UserProfile, courses: List[Course], top_k: int = 10) -> List[Recommendation]:
        """Generate popularity-based recommendations"""
        if not courses:
            return []
        
        recommendations = []
        
        for course in courses:
            # Get base popularity score
            popularity_data = self.course_popularity_scores.get(course.course_id, {
                'overall_score': 0.0,
                'rating_score': 0.0,
                'review_score': 0.0
            })
            
            base_score = popularity_data['overall_score']
            
            # Adjust score based on user preferences
            adjusted_score = self._adjust_for_user_preferences(course, profile, base_score)
            
            if adjusted_score > 0:
                recommendations.append(Recommendation(
                    course_id=course.course_id,
                    score=float(adjusted_score),
                    reason=f"Popular course (rating: {course.rating:.1f}, reviews: {course.num_reviews}, trending: {self._get_trending_reason(course)})",
                    recommendation_type=RecommendationType.CONTENT_BASED,  # Using content_based as fallback
                    confidence=float(adjusted_score)
                ))
        
        # Sort by score and return top_k
        recommendations.sort(key=lambda x: x.score, reverse=True)
        return recommendations[:top_k]
    
    def _adjust_for_user_preferences(self, course: Course, profile: UserProfile, base_score: float) -> float:
        """Adjust popularity score based on user preferences"""
        adjusted_score = base_score
        
        # Platform preference
        if course.platform.value in profile.preferred_platforms:
            adjusted_score *= 1.2
        else:
            adjusted_score *= 0.9
        
        # Experience level alignment
        experience_level = profile.experience_level.lower()
        course_difficulty = course.difficulty.value.lower()
        
        if experience_level == 'beginner' and course_difficulty == 'beginner':
            adjusted_score *= 1.3
        elif experience_level == 'intermediate' and course_difficulty in ['beginner', 'intermediate']:
            adjusted_score *= 1.2
        elif experience_level == 'advanced' and course_difficulty in ['intermediate', 'advanced']:
            adjusted_score *= 1.1
        
        # Skill alignment
        user_skills = set(profile.current_skills)
        course_skills = set(course.skills_taught)
        
        # Bonus for courses that teach skills user wants to learn
        learning_goals = set(profile.learning_goals)
        goal_alignment = len(course_skills.intersection(learning_goals))
        if goal_alignment > 0:
            adjusted_score *= (1 + 0.1 * goal_alignment)
        
        # Bonus for trending skills
        trending_bonus = 0
        for skill in course_skills:
            if skill in self.trending_skills:
                trending_bonus += 0.05
        
        adjusted_score *= (1 + trending_bonus)
        
        return adjusted_score
    
    def _get_trending_reason(self, course: Course) -> str:
        """Get trending reason for a course"""
        trending_skills_in_course = [skill for skill in course.skills_taught if skill in self.trending_skills]
        
        if trending_skills_in_course:
            return f"teaches trending skills: {', '.join(trending_skills_in_course[:2])}"
        else:
            return "not trending"
