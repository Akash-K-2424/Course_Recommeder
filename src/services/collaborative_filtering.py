from typing import List, Dict
import numpy as np
from collections import defaultdict
from ..models.recommendation import Recommendation, RecommendationType

class CollaborativeFiltering:
    """Simple item-based collaborative filtering using co-occurrence."""

    def __init__(self):
        self.co_counts = defaultdict(lambda: defaultdict(int))
        self.item_counts = defaultdict(int)

    def fit(self, user_course_histories: List[List[str]]):
        for history in user_course_histories:
            unique = sorted(set(history))
            for i, a in enumerate(unique):
                self.item_counts[a] += 1
                for b in unique[i+1:]:
                    self.co_counts[a][b] += 1
                    self.co_counts[b][a] += 1

    def recommend(self, completed_courses: List[str], top_k: int = 10) -> List[Recommendation]:
        scores = defaultdict(float)
        for c in completed_courses:
            for other, cnt in self.co_counts.get(c, {}).items():
                if other in completed_courses:
                    continue
                denom = (self.item_counts[c] * self.item_counts[other]) ** 0.5 or 1.0
                scores[other] += cnt / denom
        ranked = sorted(scores.items(), key=lambda x: -x[1])[:top_k]
        return [
            Recommendation(course_id=cid, score=float(score), reason="Similar learners also took this", recommendation_type=RecommendationType.COLLABORATIVE, confidence=float(score))
            for cid, score in ranked
        ]
