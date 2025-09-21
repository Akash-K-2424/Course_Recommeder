import unittest
from src.models.user import UserProfile
from src.scrapers.coursera_scraper import CourseraScraper
from src.services.recommendation_engine import RecommendationEngine

class SmokeTest(unittest.TestCase):
    def test_end_to_end(self):
        courses = CourseraScraper().scrape_courses('python', max_courses=4)
        engine = RecommendationEngine()
        engine.fit(courses, [[c.course_id for c in courses[:2]]])
        profile = UserProfile(user_id='u1', current_skills=['python'], target_role='data_scientist')
        recs = engine.recommend_courses(profile, courses, top_k=3)
        self.assertTrue(len(recs) > 0)

if __name__ == '__main__':
    unittest.main()
