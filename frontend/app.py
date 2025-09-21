import os
import uuid
import sys
from pathlib import Path
import streamlit as st
import pandas as pd
from typing import List
from dotenv import load_dotenv
load_dotenv()

# Ensure project root is on sys.path so `src.*` imports work when run via Streamlit
try:
    PROJECT_ROOT = Path(__file__).resolve().parents[1]
except NameError:
    # Handle case when __file__ is not available (e.g., when running with exec)
    PROJECT_ROOT = Path.cwd()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.models.user import UserProfile
from src.services.recommendation_engine import RecommendationEngine
from src.services.database_service import DatabaseService
from src.services.auth_service import AuthService
from src.scrapers.class_central_scraper import ClassCentralScraper
from src.services.kaggle_loader import KaggleCourseLoader
from src.services.csv_loader import CSVCourseLoader

st.set_page_config(page_title="Learning Path Recommender", layout="wide")

@st.cache_resource
def get_engine():
    return RecommendationEngine()

@st.cache_resource
def get_db():
    return DatabaseService()

@st.cache_resource
def get_auth():
    return AuthService()

@st.cache_data
def load_courses(query: str):
    # Preferred: Load from Kaggle dataset
    courses = []
    try:
        kaggle_loader = KaggleCourseLoader(dataset="kararhaitham/courses", file_path=None)
        courses = kaggle_loader.load(limit=200)
        if query:
            q = query.lower()
            courses = [c for c in courses if q in (c.title or "").lower() or q in (c.description or "").lower()]
    except Exception as exc:
        print(f"[frontend] Kaggle load failed, will fallback: {exc}")

    # Fallback 1: CSV file
    if not courses:
        try:
            csv_path = os.path.join(PROJECT_ROOT, "data", "raw", "sample_courses.csv")
            csv_loader = CSVCourseLoader(csv_path)
            courses = csv_loader.load(limit=200)
            if query:
                q = query.lower()
                courses = [c for c in courses if q in (c.title or "").lower() or q in (c.description or "").lower()]
        except Exception as exc:
            print(f"[frontend] CSV load failed: {exc}")

    # Fallback 2: Database
    if not courses:
        db = get_db()
        courses = db.get_courses()
        if query:
            q = query.lower()
            courses = [c for c in courses if q in (c.title or "").lower() or q in (c.description or "").lower()]

    # Fallback 3: Web scrape
    if not courses:
        scraper = ClassCentralScraper()
        courses = scraper.scrape_courses(query, max_courses=30)

    return courses

st.title("🎓 Personalized Learning Path Recommender")

# Authentication
auth = get_auth()
# Initialize session state
if 'auth_user' not in st.session_state:
    st.session_state['auth_user'] = None

# Render a dedicated full-page auth screen until logged in
if not st.session_state['auth_user']:
    st.markdown("### Welcome — Please log in")
    mode = st.radio("", ["Login", "Register"], index=0, horizontal=True)
    c1, c2, c3 = st.columns([1, 2, 1])
    with c2:
        if mode == "Login":
            li_user = st.text_input("Username", key="li_user_main")
            li_pass = st.text_input("Password", type="password", key="li_pass_main")
            if st.button("Login", use_container_width=True):
                if auth.authenticate(li_user.strip(), li_pass):
                    st.session_state['auth_user'] = li_user.strip()
                    st.success("Logged in")
                    st.experimental_rerun()
                else:
                    st.error("Invalid credentials")
        else:
            rg_user = st.text_input("New Username", key="rg_user_main")
            rg_pass = st.text_input("New Password", type="password", key="rg_pass_main")
            if st.button("Create account", use_container_width=True):
                if auth.register(rg_user.strip(), rg_pass):
                    st.success("Registered successfully. Please switch to Login.")
                else:
                    st.error("Registration failed. Username may already exist.")

    st.stop()

# Sidebar account when logged in
with st.sidebar:
    st.subheader(f"Logged in as: {st.session_state['auth_user']}")
    if st.button("Logout"):
        st.session_state['auth_user'] = None
        st.experimental_rerun()

with st.sidebar:
    st.header("Your Profile")
    user_id = st.text_input("User ID", value=str(uuid.uuid4())[:8])
    target_role = st.selectbox("Career Goal", ["data_scientist", "ml_engineer", "backend_developer"]) 
    current_skills = st.text_input("Current Skills (comma-separated)", value="python, statistics")
    if isinstance(current_skills, str):
        current_skills = [s.strip() for s in current_skills.split(',') if s.strip()]
    experience_level = st.select_slider("Experience", options=["beginner", "intermediate", "advanced"], value="beginner")
    learning_goals = st.text_input("Learning Goals (comma-separated)")
    preferred_platforms = st.multiselect("Preferred Platforms", ["coursera", "udemy", "nptel", "edx"]) 
    completed_courses = st.text_area("Completed Course IDs (comma-separated)")
    completed_courses = [c.strip() for c in completed_courses.split(',') if c.strip()]

query = st.text_input("What do you want to learn?", value="machine learning")

if st.button("Generate Recommendations"):
    courses = load_courses(query)
    if not courses:
        st.warning("No courses found from the selected data source. Try a different source or query.")
    engine = get_engine()

    # Include the search query itself as a learning goal to enrich similarity
    parsed_goals = [g.strip() for g in learning_goals.split(',') if g.strip()]
    if query and query not in parsed_goals:
        parsed_goals = parsed_goals + [query]

    profile = UserProfile(
        user_id=user_id,
        current_skills=current_skills,
        target_role=target_role,
        experience_level=experience_level,
        learning_goals=parsed_goals,
        preferred_platforms=preferred_platforms,
        completed_courses=completed_courses,
    )

    engine.fit(courses, user_histories=[])

    recs = engine.recommend_courses(profile, courses, top_k=10)

    course_by_id = {c.course_id: c for c in courses}

    st.subheader("Course Recommendations")
    if recs:
        def to_provider_string(course):
            provider = getattr(course, 'platform', '')
            return getattr(provider, 'value', str(provider)) if provider is not None else ''
        rec_df = pd.DataFrame([{
            'course_id': r.course_id,
            'title': getattr(course_by_id.get(r.course_id, None), 'title', ''),
            'provider': to_provider_string(course_by_id.get(r.course_id, None)),
            'url': getattr(course_by_id.get(r.course_id, None), 'url', ''),
            'score': round(r.score or 0, 4),
            'reason': r.reason,
            'type': r.recommendation_type.value
        } for r in recs])
        if 'score' in rec_df.columns:
            rec_df = rec_df.sort_values(by='score', ascending=False)
        st.dataframe(rec_df, use_container_width=True)
    else:
        st.info("No recommendations could be generated. Try adding more skills or switching data source.")

    path = engine.build_learning_path(profile, courses, top_k=10)
    gaps = engine.analyze_skill_gaps(profile)

    st.subheader("Learning Path")
    if path.steps:
        for step in path.steps:
            with st.expander(f"Step {step['order']}: {step['step_name']} ({step['estimated_weeks']} weeks)"):
                st.write("Skills learned:", ', '.join(step['skills_learned']) or "N/A")
                detailed = []
                for r in step['courses']:
                    cid = r['course_id'] if isinstance(r, dict) else getattr(r, 'course_id', '')
                    c = course_by_id.get(cid)
                    provider = getattr(c, 'platform', '') if c else ''
                    provider_str = getattr(provider, 'value', str(provider)) if provider else ''
                    detailed.append({
                        'course_id': getattr(c, 'course_id', '') if c else cid,
                        'title': getattr(c, 'title', '') if c else '',
                        'provider': provider_str,
                        'url': getattr(c, 'url', '') if c else '',
                        'score': round((r.get('score') if isinstance(r, dict) else getattr(r, 'score', 0)) or 0, 4),
                        'recommendation_type': (r.get('recommendation_type') if isinstance(r, dict) else getattr(r, 'recommendation_type', '')) if isinstance(r, dict) else getattr(r, 'recommendation_type', ''),
                        'confidence': (r.get('confidence') if isinstance(r, dict) else getattr(r, 'confidence', '')) if isinstance(r, dict) else getattr(r, 'confidence', ''),
                    })
                step_df = pd.DataFrame(detailed)
                st.dataframe(step_df, use_container_width=True)
    else:
        st.info("No learning path available.")

    st.subheader("Skill Gap Analysis")
    st.json(gaps)
else:
    st.info("Fill your profile and click Generate Recommendations")
