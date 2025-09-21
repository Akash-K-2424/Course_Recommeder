from typing import List, Optional
import os
import pandas as pd
from ..models.course import Course, CoursePlatform, DifficultyLevel


class CSVCourseLoader:
    """Loads courses from a CSV file and maps them into Course models."""

    def __init__(self, file_path: str):
        self.file_path = file_path

    def load(self, limit: Optional[int] = None) -> List[Course]:
        if not os.path.exists(self.file_path):
            raise FileNotFoundError(f"CSV file not found: {self.file_path}")

        df: pd.DataFrame = pd.read_csv(self.file_path)

        rename_map = {
            "course_title": "title",
            "course_url": "url",
            "provider": "platform",
            "instructor_name": "instructor",
            "num_reviews": "reviews",
            "level": "difficulty",
        }
        df = df.rename(columns=rename_map)

        courses: List[Course] = []
        for _, row in df.iterrows():
            title = str(row.get("title", "")).strip()
            if not title:
                continue
            url = str(row.get("url", "")).strip()
            platform_raw = str(row.get("platform", "coursera")).lower()
            platform = self._parse_platform(platform_raw)
            description = str(row.get("description", title))
            instructor = str(row.get("instructor", ""))
            rating = float(row.get("rating", 0) or 0)
            reviews = int(row.get("reviews", row.get("num_reviews", 0)) or 0)
            price = float(row.get("price", 0) or 0)
            duration_hours = float(row.get("duration", 0) or 0)
            diff_raw = str(row.get("difficulty", row.get("level", "beginner"))).lower()
            difficulty = self._parse_difficulty(diff_raw)

            # Extract skills from title and description
            skills_taught = self._extract_skills_from_text(f"{title} {description}")

            course = Course(
                course_id=f"csv_{abs(hash(url or title))}",
                title=title,
                description=description,
                platform=platform,
                url=url,
                instructor=instructor,
                duration_hours=duration_hours,
                difficulty=difficulty,
                rating=rating,
                num_reviews=reviews,
                price=price,
                skills_taught=skills_taught,
                categories=[],
                tags=skills_taught,
                syllabus=[],
                learning_outcomes=[],
            )
            courses.append(course)
            if limit and len(courses) >= limit:
                break

        return courses

    def _parse_platform(self, text: str) -> CoursePlatform:
        if "coursera" in text:
            return CoursePlatform.COURSERA
        if "udemy" in text:
            return CoursePlatform.UDEMY
        if "nptel" in text:
            return CoursePlatform.NPTEL
        if "edx" in text:
            return CoursePlatform.EDX
        return CoursePlatform.COURSERA

    def _parse_difficulty(self, text: str) -> DifficultyLevel:
        text = text.lower()
        if "advanced" in text:
            return DifficultyLevel.ADVANCED
        if "intermediate" in text or "middle" in text:
            return DifficultyLevel.INTERMEDIATE
        return DifficultyLevel.BEGINNER

    def _extract_skills_from_text(self, text: str) -> List[str]:
        """Extract skills from course description/text"""
        skills_keywords = [
            'python', 'java', 'javascript', 'react', 'angular', 'vue', 'node.js',
            'sql', 'mongodb', 'postgresql', 'mysql', 'redis',
            'machine learning', 'deep learning', 'neural networks', 'tensorflow', 'pytorch',
            'data science', 'pandas', 'numpy', 'scikit-learn', 'matplotlib', 'seaborn',
            'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins',
            'git', 'github', 'gitlab', 'ci/cd', 'devops',
            'html', 'css', 'bootstrap', 'sass', 'less',
            'api', 'rest', 'graphql', 'microservices',
            'statistics', 'probability', 'linear algebra', 'calculus',
            'nlp', 'natural language processing', 'computer vision', 'opencv'
        ]
        
        found_skills = []
        text_lower = text.lower()
        for skill in skills_keywords:
            if skill in text_lower:
                found_skills.append(skill)
        
        return found_skills



