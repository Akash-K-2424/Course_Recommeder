from typing import List, Optional
from urllib.parse import urljoin
from .course_scraper import CourseScraper
from ..models.course import Course, CoursePlatform, DifficultyLevel


class ClassCentralScraper(CourseScraper):
    """Scrapes public search results from Class Central to gather real courses.

    Note: This scraper parses static HTML and may break if Class Central changes markup.
    It avoids JavaScript and authentication so it works in simple environments.
    """

    def __init__(self):
        super().__init__()
        self.base_url = "https://www.classcentral.com"
        self.search_url = f"{self.base_url}/search"

    def scrape_courses(self, query: str, max_courses: int = 30) -> List[Course]:
        courses: List[Course] = []
        try:
            params = {"q": query}
            resp = self.session.get(self.search_url, params=params, timeout=15)
            resp.raise_for_status()
            self._delay()

            from bs4 import BeautifulSoup

            soup = BeautifulSoup(resp.text, "html.parser")

            # Result cards are typically within <a> tags with data-name="course"
            # Fallback to generic card selector if needed.
            anchors = soup.select('a[data-name="course"], a.course-name, a.color-charcoal')
            seen = set()
            for a in anchors:
                href = a.get("href") or ""
                title = a.get_text(strip=True)
                if not href or not title:
                    continue
                url = href if href.startswith("http") else urljoin(self.base_url, href)
                if url in seen:
                    continue
                seen.add(url)

                # Infer provider/platform from URL
                platform = self._infer_platform_from_url(url)

                # Attempt to read sibling/parent snippets for description
                description = ""
                parent = a.find_parent()
                if parent is not None:
                    # common pattern: next elements contain summary/description
                    desc_el = parent.find(class_="text-3") or parent.find(class_="text-2")
                    if desc_el:
                        description = self._clean_text(desc_el.get_text(" ", strip=True))

                # Build skills list heuristically from title/description
                skills = list({*self._extract_skills_from_text(title), *self._extract_skills_from_text(description)})

                course = Course(
                    course_id=f"cc_{abs(hash(url))}",
                    title=title,
                    description=description or title,
                    platform=platform,
                    url=url,
                    instructor="",
                    duration_hours=0.0,
                    difficulty=DifficultyLevel.BEGINNER,
                    rating=0.0,
                    num_reviews=0,
                    price=0.0,
                    skills_taught=skills,
                    categories=[],
                    tags=skills,
                    syllabus=[],
                    learning_outcomes=[],
                )

                courses.append(course)
                if len(courses) >= max_courses:
                    break

        except Exception as exc:
            print(f"[ClassCentralScraper] Error scraping: {exc}")

        return courses

    def scrape_course_details(self, course_url: str) -> Optional[Course]:
        # Not used; search results are sufficient for now
        return None

    def _infer_platform_from_url(self, url: str) -> CoursePlatform:
        lower = url.lower()
        if "coursera.org" in lower:
            return CoursePlatform.COURSERA
        if "udemy.com" in lower:
            return CoursePlatform.UDEMY
        if "nptel.ac.in" in lower:
            return CoursePlatform.NPTEL
        if "edx.org" in lower or "edx" in lower:
            return CoursePlatform.EDX
        return CoursePlatform.EDX


