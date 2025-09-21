from abc import ABC, abstractmethod
from typing import List, Dict, Optional
import requests
from bs4 import BeautifulSoup
import time
import random
from ..models.course import Course, CoursePlatform, DifficultyLevel

class CourseScraper(ABC):
    """Abstract base class for course scrapers"""
    
    def __init__(self, delay_range: tuple = (1, 3)):
        self.delay_range = delay_range
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
    
    def _delay(self):
        """Add random delay between requests"""
        delay = random.uniform(*self.delay_range)
        time.sleep(delay)
    
    @abstractmethod
    def scrape_courses(self, query: str, max_courses: int = 50) -> List[Course]:
        """Scrape courses based on query"""
        pass
    
    @abstractmethod
    def scrape_course_details(self, course_url: str) -> Optional[Course]:
        """Scrape detailed information for a specific course"""
        pass
    
    def _parse_difficulty(self, difficulty_text: str) -> DifficultyLevel:
        """Parse difficulty text to enum"""
        difficulty_text = difficulty_text.lower()
        if 'beginner' in difficulty_text:
            return DifficultyLevel.BEGINNER
        elif 'intermediate' in difficulty_text:
            return DifficultyLevel.INTERMEDIATE
        elif 'advanced' in difficulty_text:
            return DifficultyLevel.ADVANCED
        else:
            return DifficultyLevel.BEGINNER
    
    def _extract_skills_from_text(self, text: str) -> List[str]:
        """Extract skills from course description/text"""
        # Common tech skills to look for
        skills_keywords = [
            'python', 'java', 'javascript', 'react', 'angular', 'vue', 'node.js',
            'sql', 'mongodb', 'postgresql', 'mysql', 'redis',
            'machine learning', 'deep learning', 'neural networks', 'tensorflow', 'pytorch',
            'data science', 'pandas', 'numpy', 'scikit-learn', 'matplotlib', 'seaborn',
            'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins',
            'git', 'github', 'gitlab', 'ci/cd', 'devops',
            'html', 'css', 'bootstrap', 'sass', 'less',
            'api', 'rest', 'graphql', 'microservices',
            'statistics', 'probability', 'linear algebra', 'calculus'
        ]
        
        found_skills = []
        text_lower = text.lower()
        for skill in skills_keywords:
            if skill in text_lower:
                found_skills.append(skill)
        
        return found_skills
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        if not text:
            return ""
        return ' '.join(text.split())
