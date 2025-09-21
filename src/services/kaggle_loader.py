from typing import List, Optional
import os
import glob
import pandas as pd

try:
    import kagglehub as kh
except Exception:  # pragma: no cover - optional dependency
    kh = None

from ..models.course import Course, CoursePlatform, DifficultyLevel


class KaggleCourseLoader:
    """Loads courses from a Kaggle dataset and maps them into Course models."""

    def __init__(self, dataset: str = "kararhaitham/courses", file_path: Optional[str] = None):
        self.dataset = dataset
        self.file_path = file_path  # may be None; we'll detect a CSV

    def load(self, limit: Optional[int] = None) -> List[Course]:
        if kh is None:
            raise ImportError("kagglehub is not installed. Please `pip install kagglehub`. ")

        try:
            download_dir = kh.download(self.dataset)
        except AttributeError:
            # Fallback for different kagglehub versions
            import kaggle
            kaggle.api.dataset_download_files(self.dataset, unzip=True)
            download_dir = os.path.join(os.getcwd(), self.dataset.split('/')[-1])

        # Determine which CSV to read
        csv_path: Optional[str] = None
        if self.file_path:
            candidate = os.path.join(download_dir, self.file_path)
            if os.path.isfile(candidate):
                csv_path = candidate
        if csv_path is None:
            # find first CSV
            csvs = glob.glob(os.path.join(download_dir, "**", "*.csv"), recursive=True)
            if not csvs:
                raise FileNotFoundError(f"No CSV files found in downloaded dataset at {download_dir}")
            csv_path = sorted(csvs)[0]

        df: pd.DataFrame = pd.read_csv(csv_path)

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
            platform_raw = str(row.get("platform", "kaggle")).lower()
            platform = self._parse_platform(platform_raw)
            description = str(row.get("description", title))
            instructor = str(row.get("instructor", ""))
            rating = float(row.get("rating", 0) or 0)
            reviews = int(row.get("reviews", row.get("num_reviews", 0)) or 0)
            price = float(row.get("price", 0) or 0)
            duration_hours = float(row.get("duration", 0) or 0)
            diff_raw = str(row.get("difficulty", row.get("level", "beginner"))).lower()
            difficulty = self._parse_difficulty(diff_raw)

            course = Course(
                course_id=f"kaggle_{abs(hash(url or title))}",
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
                skills_taught=[],
                categories=[],
                tags=[],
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
        return CoursePlatform.KAGGLE

    def _parse_difficulty(self, text: str) -> DifficultyLevel:
        text = text.lower()
        if "advanced" in text:
            return DifficultyLevel.ADVANCED
        if "intermediate" in text or "middle" in text:
            return DifficultyLevel.INTERMEDIATE
        return DifficultyLevel.BEGINNER


