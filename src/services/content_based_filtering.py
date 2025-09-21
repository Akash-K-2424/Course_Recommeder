from typing import List, Dict, Tuple
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from ..models.course import Course
from ..models.recommendation import Recommendation, RecommendationType

class ContentBasedFiltering:
    """Content-based recommender using TF-IDF over course text fields"""

    def __init__(self):
        self.vectorizer = TfidfVectorizer(stop_words='english', max_features=5000)
        self.course_matrix = None
        self.course_ids: List[str] = []

    def fit(self, courses: List[Course]):
        corpus = [
            f"{c.title} {c.description} {' '.join(c.skills_taught)} {' '.join(c.tags)} {' '.join(c.syllabus)}"
            for c in courses
        ]
        if not corpus:
            self.course_matrix = None
            self.course_ids = []
            return
        self.course_matrix = self.vectorizer.fit_transform(corpus)
        self.course_ids = [c.course_id for c in courses]

    def recommend(self, user_profile: Dict, courses: List[Course], top_k: int = 10) -> List[Recommendation]:
        if self.course_matrix is None or not courses:
            return []
        # Build a pseudo-document from user's skills and goals
        user_doc = ' '.join(user_profile.get('current_skills', []) + [user_profile.get('target_role', '')] + user_profile.get('learning_goals', []))
        user_vec = self.vectorizer.transform([user_doc])
        sims = cosine_similarity(user_vec, self.course_matrix)[0]
        ranked_idx = np.argsort(-sims)[:top_k]
        recs: List[Recommendation] = []
        for idx in ranked_idx:
            recs.append(Recommendation(
                course_id=self.course_ids[idx],
                score=float(sims[idx]),
                reason="Content similarity to your skills and goals",
                recommendation_type=RecommendationType.CONTENT_BASED,
                confidence=float(sims[idx])
            ))
        return recs
