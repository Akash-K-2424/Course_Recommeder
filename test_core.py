#!/usr/bin/env python3
"""
Test script to verify core functionality of the Learning Path Recommender
"""
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.models.user import UserProfile
from src.models.course import Course, CoursePlatform, DifficultyLevel
from src.services.recommendation_engine import RecommendationEngine
from src.services.kaggle_loader import KaggleCourseLoader
from src.services.skill_graph_service import SkillGraphService

def test_core_functionality():
    """Test the core recommendation functionality"""
    print("🧪 Testing Core Functionality...")
    
    try:
        # 1. Test User Profile Creation
        print("1. Testing User Profile Creation...")
        profile = UserProfile(
            user_id="test_user_001",
            current_skills=["python", "statistics"],
            target_role="data_scientist",
            experience_level="beginner",
            learning_goals=["machine learning", "deep learning"],
            preferred_platforms=["coursera", "udemy"]
        )
        print(f"   ✅ User profile created: {profile.user_id}")
        
        # 2. Test Course Creation
        print("2. Testing Course Creation...")
        sample_course = Course(
            course_id="test_course_001",
            title="Introduction to Machine Learning",
            description="Learn the fundamentals of machine learning with Python",
            platform=CoursePlatform.COURSERA,
            url="https://example.com/course1",
            instructor="Dr. Smith",
            duration_hours=40.0,
            difficulty=DifficultyLevel.BEGINNER,
            rating=4.5,
            num_reviews=1000,
            price=49.99,
            skills_taught=["python", "machine learning", "pandas", "scikit-learn"],
            categories=["data science", "machine learning"],
            tags=["python", "ml", "beginner"]
        )
        print(f"   ✅ Sample course created: {sample_course.title}")
        
        # 3. Test Recommendation Engine
        print("3. Testing Recommendation Engine...")
        engine = RecommendationEngine()
        
        # Create sample courses
        courses = [
            sample_course,
            Course(
                course_id="test_course_002",
                title="Advanced Python for Data Science",
                description="Advanced Python techniques for data analysis",
                platform=CoursePlatform.UDEMY,
                url="https://example.com/course2",
                instructor="Dr. Johnson",
                duration_hours=30.0,
                difficulty=DifficultyLevel.INTERMEDIATE,
                rating=4.7,
                num_reviews=500,
                price=39.99,
                skills_taught=["python", "pandas", "numpy", "matplotlib"],
                categories=["programming", "data science"],
                tags=["python", "data analysis"]
            )
        ]
        
        # Fit the engine
        engine.fit(courses, user_histories=[])
        
        # Get recommendations
        recommendations = engine.recommend_courses(profile, courses, top_k=5)
        print(f"   ✅ Generated {len(recommendations)} recommendations")
        
        for i, rec in enumerate(recommendations, 1):
            print(f"      {i}. {rec.course_id} (score: {rec.score:.3f}) - {rec.reason}")
        
        # 4. Test Learning Path Generation
        print("4. Testing Learning Path Generation...")
        learning_path = engine.build_learning_path(profile, courses, top_k=5)
        print(f"   ✅ Learning path created with {len(learning_path.steps)} steps")
        
        for step in learning_path.steps:
            print(f"      Step {step['order']}: {step['step_name']} ({step['estimated_weeks']} weeks)")
            print(f"         Skills: {', '.join(step['skills_learned'])}")
        
        # 5. Test Skill Gap Analysis
        print("5. Testing Skill Gap Analysis...")
        skill_gaps = engine.analyze_skill_gaps(profile)
        print(f"   ✅ Skill gap analysis completed")
        print(f"      Missing skills: {skill_gaps.get('missing_skills', [])}")
        
        print("\n🎉 All core functionality tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_data_loading():
    """Test data loading functionality"""
    print("\n📊 Testing Data Loading...")
    
    try:
        # Test Kaggle loader (this might fail if kagglehub is not properly configured)
        print("1. Testing Kaggle Course Loader...")
        try:
            kaggle_loader = KaggleCourseLoader(dataset="kararhaitham/courses", file_path=None)
            courses = kaggle_loader.load(limit=5)
            print(f"   ✅ Loaded {len(courses)} courses from Kaggle")
        except Exception as e:
            print(f"   ⚠️  Kaggle loader failed (expected if not configured): {e}")
        
        # Test skill graph service
        print("2. Testing Skill Graph Service...")
        skill_service = SkillGraphService()
        gaps = skill_service.get_skill_gaps(["python"], "data_scientist")
        print(f"   ✅ Skill graph service working")
        print(f"      Missing skills: {gaps.get('missing_skills', [])}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error during data loading test: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🚀 Learning Path Recommender - Core Functionality Test")
    print("=" * 60)
    
    success = test_core_functionality()
    success &= test_data_loading()
    
    if success:
        print("\n✅ All tests passed! The core functionality is working.")
    else:
        print("\n❌ Some tests failed. Check the errors above.")
        sys.exit(1)



