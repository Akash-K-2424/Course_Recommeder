#!/usr/bin/env python3
"""
AI-Powered Personalized Learning Path Recommender
Main entry point for the application
"""

import os
import sys
from pathlib import Path
import argparse
import json
from typing import List, Dict

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.models.user import UserProfile
from src.models.course import Course
from src.services.recommendation_engine import RecommendationEngine
from src.services.csv_loader import CSVCourseLoader
from src.services.kaggle_loader import KaggleCourseLoader
from src.services.skill_graph_service import SkillGraphService


def load_courses_from_csv(csv_path: str, limit: int = None) -> List[Course]:
    """Load courses from CSV file"""
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"CSV file not found: {csv_path}")
    
    loader = CSVCourseLoader(csv_path)
    return loader.load(limit=limit)


def load_courses_from_kaggle(dataset: str, limit: int = None) -> List[Course]:
    """Load courses from Kaggle dataset"""
    try:
        loader = KaggleCourseLoader(dataset=dataset, file_path=None)
        return loader.load(limit=limit)
    except Exception as e:
        print(f"Failed to load from Kaggle: {e}")
        return []


def create_sample_user_profile() -> UserProfile:
    """Create a sample user profile for demonstration"""
    return UserProfile(
        user_id="demo_user_001",
        current_skills=["python", "statistics"],
        target_role="data_scientist",
        experience_level="beginner",
        learning_goals=["machine learning", "data analysis"],
        preferred_platforms=["coursera", "udemy"],
        completed_courses=[]
    )


def print_recommendations(recommendations: List, courses: List[Course]):
    """Print recommendations in a formatted way"""
    course_by_id = {c.course_id: c for c in courses}
    
    print("\n📚 Course Recommendations:")
    print("=" * 60)
    
    for i, rec in enumerate(recommendations, 1):
        course = course_by_id.get(rec.course_id)
        if course:
            print(f"{i:2d}. {course.title}")
            print(f"    Platform: {course.platform.value.title()}")
            print(f"    Rating: {course.rating:.1f} ({course.num_reviews} reviews)")
            print(f"    Duration: {course.duration_hours:.0f} hours")
            print(f"    Price: ${course.price:.2f}" if course.price > 0 else "    Price: Free")
            print(f"    Score: {rec.score:.3f}")
            print(f"    Reason: {rec.reason}")
            print(f"    Skills: {', '.join(course.skills_taught)}")
            print()


def print_learning_path(learning_path):
    """Print learning path in a formatted way"""
    print("\n🛤️ Learning Path:")
    print("=" * 60)
    print(f"Target Role: {learning_path.target_role}")
    print(f"Estimated Duration: {learning_path.estimated_duration} weeks")
    print()
    
    for step in learning_path.steps:
        print(f"Step {step['order']}: {step['step_name']} ({step['estimated_weeks']} weeks)")
        print(f"Skills you'll learn: {', '.join(step['skills_learned']) or 'N/A'}")
        print(f"Number of courses: {len(step['courses'])}")
        print()


def print_skill_gaps(skill_gaps: Dict):
    """Print skill gap analysis"""
    print("\n🔍 Skill Gap Analysis:")
    print("=" * 60)
    
    missing_skills = skill_gaps.get('missing_skills', [])
    if missing_skills:
        print("Missing Skills:")
        for skill in missing_skills:
            print(f"  • {skill}")
    else:
        print("No missing skills identified!")
    
    print()
    
    learning_paths = skill_gaps.get('learning_paths', {})
    if learning_paths:
        print("Learning Paths for Missing Skills:")
        for skill, path in learning_paths.items():
            if path:
                print(f"  {skill}: {' → '.join(path)}")


def demo_mode():
    """Run the application in demo mode"""
    print("🎓 AI-Powered Personalized Learning Path Recommender")
    print("=" * 60)
    print("Running in DEMO mode with sample data...")
    
    # Load sample courses
    csv_path = os.path.join(PROJECT_ROOT, "data", "raw", "sample_courses.csv")
    courses = load_courses_from_csv(csv_path, limit=10)
    print(f"✅ Loaded {len(courses)} courses from sample data")
    
    # Create sample user profile
    profile = create_sample_user_profile()
    print(f"✅ Created user profile: {profile.user_id}")
    print(f"   Current skills: {', '.join(profile.current_skills)}")
    print(f"   Target role: {profile.target_role}")
    print(f"   Learning goals: {', '.join(profile.learning_goals)}")
    
    # Initialize recommendation engine
    engine = RecommendationEngine()
    engine.fit(courses, user_histories=[])
    print("✅ Recommendation engine initialized")
    
    # Generate recommendations
    recommendations = engine.recommend_courses(profile, courses, top_k=5)
    print_recommendations(recommendations, courses)
    
    # Generate learning path
    learning_path = engine.build_learning_path(profile, courses, top_k=5)
    print_learning_path(learning_path)
    
    # Analyze skill gaps
    skill_gaps = engine.analyze_skill_gaps(profile)
    print_skill_gaps(skill_gaps)
    
    print("\n🎉 Demo completed successfully!")
    print("\nTo run the interactive Streamlit app:")
    print("  streamlit run frontend/simple_app.py")


def interactive_mode():
    """Run the application in interactive mode"""
    print("🎓 AI-Powered Personalized Learning Path Recommender")
    print("=" * 60)
    print("Interactive Mode - Please provide your information:")
    
    # Get user input
    user_id = input("User ID (or press Enter for auto-generated): ").strip()
    if not user_id:
        import uuid
        user_id = str(uuid.uuid4())[:8]
    
    print("\nAvailable career goals:")
    print("1. data_scientist")
    print("2. ml_engineer") 
    print("3. backend_developer")
    print("4. data_analyst")
    
    role_choice = input("Select career goal (1-4): ").strip()
    role_map = {"1": "data_scientist", "2": "ml_engineer", "3": "backend_developer", "4": "data_analyst"}
    target_role = role_map.get(role_choice, "data_scientist")
    
    current_skills_input = input("Current skills (comma-separated, e.g., python, statistics): ").strip()
    current_skills = [s.strip() for s in current_skills_input.split(',') if s.strip()]
    
    learning_goals_input = input("Learning goals (comma-separated, e.g., machine learning, data analysis): ").strip()
    learning_goals = [g.strip() for g in learning_goals_input.split(',') if g.strip()]
    
    experience_level = input("Experience level (beginner/intermediate/advanced): ").strip().lower()
    if experience_level not in ["beginner", "intermediate", "advanced"]:
        experience_level = "beginner"
    
    # Create user profile
    profile = UserProfile(
        user_id=user_id,
        current_skills=current_skills,
        target_role=target_role,
        experience_level=experience_level,
        learning_goals=learning_goals,
        preferred_platforms=["coursera", "udemy"],
        completed_courses=[]
    )
    
    # Load courses
    csv_path = os.path.join(PROJECT_ROOT, "data", "raw", "sample_courses.csv")
    courses = load_courses_from_csv(csv_path, limit=20)
    
    # Generate recommendations
    engine = RecommendationEngine()
    engine.fit(courses, user_histories=[])
    
    recommendations = engine.recommend_courses(profile, courses, top_k=5)
    print_recommendations(recommendations, courses)
    
    # Generate learning path
    learning_path = engine.build_learning_path(profile, courses, top_k=5)
    print_learning_path(learning_path)
    
    # Analyze skill gaps
    skill_gaps = engine.analyze_skill_gaps(profile)
    print_skill_gaps(skill_gaps)


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="AI-Powered Personalized Learning Path Recommender")
    parser.add_argument("--mode", choices=["demo", "interactive", "streamlit"], 
                       default="demo", help="Run mode")
    parser.add_argument("--csv", type=str, help="Path to CSV file with courses")
    parser.add_argument("--kaggle", type=str, help="Kaggle dataset name")
    parser.add_argument("--limit", type=int, default=10, help="Limit number of courses to load")
    
    args = parser.parse_args()
    
    if args.mode == "demo":
        demo_mode()
    elif args.mode == "interactive":
        interactive_mode()
    elif args.mode == "streamlit":
        print("To run the Streamlit app, use:")
        print("  streamlit run frontend/simple_app.py")
        print("\nOr for the full app with authentication:")
        print("  streamlit run frontend/app.py")


if __name__ == "__main__":
    main()
