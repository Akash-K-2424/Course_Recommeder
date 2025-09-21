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
from src.services.csv_loader import CSVCourseLoader

st.set_page_config(page_title="Learning Path Recommender", layout="wide")

@st.cache_resource
def get_engine():
    return RecommendationEngine()

@st.cache_data
def load_courses(query: str):
    """Load courses from CSV file"""
    courses = []
    try:
        csv_path = os.path.join(PROJECT_ROOT, "data", "raw", "sample_courses.csv")
        csv_loader = CSVCourseLoader(csv_path)
        courses = csv_loader.load(limit=200)
        if query:
            q = query.lower()
            courses = [c for c in courses if q in (c.title or "").lower() or q in (c.description or "").lower()]
    except Exception as exc:
        st.error(f"Failed to load courses: {exc}")
    
    return courses

st.title("🎓 Personalized Learning Path Recommender")
st.markdown("Get personalized course recommendations based on your skills and career goals!")

# User Profile Section
st.header("Your Profile")
col1, col2 = st.columns(2)

with col1:
    user_id = st.text_input("User ID", value=str(uuid.uuid4())[:8])
    target_role = st.selectbox("Career Goal", ["data_scientist", "ml_engineer", "backend_developer", "data_analyst"])
    current_skills = st.text_input("Current Skills (comma-separated)", value="python, statistics")
    experience_level = st.select_slider("Experience Level", options=["beginner", "intermediate", "advanced"], value="beginner")

with col2:
    learning_goals = st.text_input("Learning Goals (comma-separated)", value="machine learning, data analysis")
    preferred_platforms = st.multiselect("Preferred Platforms", ["coursera", "udemy", "nptel", "edx"], default=["coursera", "udemy"])
    completed_courses = st.text_area("Completed Course IDs (comma-separated)", placeholder="course1, course2, ...")

# Parse inputs
if isinstance(current_skills, str):
    current_skills = [s.strip() for s in current_skills.split(',') if s.strip()]
if isinstance(learning_goals, str):
    learning_goals = [g.strip() for g in learning_goals.split(',') if g.strip()]
if isinstance(completed_courses, str):
    completed_courses = [c.strip() for c in completed_courses.split(',') if c.strip()]

# Search query
query = st.text_input("What do you want to learn?", value="machine learning")

# Generate recommendations button
if st.button("🚀 Generate Recommendations", type="primary"):
    with st.spinner("Loading courses and generating recommendations..."):
        # Load courses
        courses = load_courses(query)
        
        if not courses:
            st.warning("No courses found. Please try a different search query.")
            st.stop()
        
        # Create user profile
        profile = UserProfile(
            user_id=user_id,
            current_skills=current_skills,
            target_role=target_role,
            experience_level=experience_level,
            learning_goals=learning_goals,
            preferred_platforms=preferred_platforms,
            completed_courses=completed_courses,
        )
        
        # Get recommendation engine
        engine = get_engine()
        engine.fit(courses, user_histories=[])
        
        # Generate recommendations
        recommendations = engine.recommend_courses(profile, courses, top_k=10)
        
        # Display results
        if recommendations:
            st.header("📚 Course Recommendations")
            
            # Create recommendations dataframe
            course_by_id = {c.course_id: c for c in courses}
            rec_data = []
            for rec in recommendations:
                course = course_by_id.get(rec.course_id)
                if course:
                    rec_data.append({
                        'Title': course.title,
                        'Platform': course.platform.value.title(),
                        'Rating': f"{course.rating:.1f}",
                        'Duration': f"{course.duration_hours:.0f}h",
                        'Price': f"${course.price:.2f}" if course.price > 0 else "Free",
                        'Score': f"{rec.score:.3f}",
                        'Reason': rec.reason,
                        'URL': course.url
                    })
            
            if rec_data:
                rec_df = pd.DataFrame(rec_data)
                st.dataframe(rec_df, use_container_width=True)
                
                # Learning Path
                st.header("🛤️ Learning Path")
                learning_path = engine.build_learning_path(profile, courses, top_k=10)
                
                if learning_path.steps:
                    for step in learning_path.steps:
                        with st.expander(f"Step {step['order']}: {step['step_name']} ({step['estimated_weeks']} weeks)"):
                            st.write("**Skills you'll learn:**", ', '.join(step['skills_learned']) or "N/A")
                            
                            # Show courses in this step
                            step_courses = []
                            for rec in step['courses']:
                                course_id = rec.get('course_id') if isinstance(rec, dict) else getattr(rec, 'course_id', '')
                                course = course_by_id.get(course_id)
                                if course:
                                    step_courses.append({
                                        'Course': course.title,
                                        'Platform': course.platform.value.title(),
                                        'Rating': f"{course.rating:.1f}",
                                        'Score': f"{rec.get('score', 0):.3f}" if isinstance(rec, dict) else f"{getattr(rec, 'score', 0):.3f}"
                                    })
                            
                            if step_courses:
                                st.dataframe(pd.DataFrame(step_courses), use_container_width=True)
                else:
                    st.info("No learning path available.")
                
                # Skill Gap Analysis
                st.header("🔍 Skill Gap Analysis")
                skill_gaps = engine.analyze_skill_gaps(profile)
                
                col1, col2 = st.columns(2)
                with col1:
                    st.subheader("Missing Skills")
                    missing_skills = skill_gaps.get('missing_skills', [])
                    if missing_skills:
                        for skill in missing_skills:
                            st.write(f"• {skill}")
                    else:
                        st.write("No missing skills identified!")
                
                with col2:
                    st.subheader("Learning Paths for Missing Skills")
                    learning_paths = skill_gaps.get('learning_paths', {})
                    for skill, path in learning_paths.items():
                        if path:
                            st.write(f"**{skill}:** {' → '.join(path)}")
                
            else:
                st.warning("No recommendations could be generated. Try adjusting your profile or search query.")
        else:
            st.warning("No recommendations could be generated. Try adjusting your profile or search query.")

# Footer
st.markdown("---")
st.markdown("Built with ❤️ using Streamlit and scikit-learn")



