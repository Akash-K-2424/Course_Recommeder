#!/usr/bin/env python3
"""
End-to-end test for the Learning Path Recommender
"""
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.models.user import UserProfile
from src.services.recommendation_engine import RecommendationEngine
from src.services.csv_loader import CSVCourseLoader

def test_end_to_end():
    """Test the complete recommendation pipeline"""
    print("🚀 Testing End-to-End Recommendation Pipeline")
    print("=" * 60)
    
    try:
        # 1. Load sample courses
        print("1. Loading sample courses...")
        csv_path = os.path.join(PROJECT_ROOT, "data", "raw", "sample_courses.csv")
        csv_loader = CSVCourseLoader(csv_path)
        courses = csv_loader.load(limit=10)
        print(f"   ✅ Loaded {len(courses)} courses")
        
        # 2. Create user profiles for different scenarios
        print("\n2. Testing different user profiles...")
        
        # Beginner Data Scientist
        beginner_profile = UserProfile(
            user_id="beginner_001",
            current_skills=["python"],
            target_role="data_scientist",
            experience_level="beginner",
            learning_goals=["machine learning", "data analysis"],
            preferred_platforms=["coursera", "udemy"]
        )
        
        # Intermediate ML Engineer
        intermediate_profile = UserProfile(
            user_id="intermediate_001",
            current_skills=["python", "statistics", "pandas"],
            target_role="ml_engineer",
            experience_level="intermediate",
            learning_goals=["deep learning", "neural networks"],
            preferred_platforms=["coursera", "edx"]
        )
        
        profiles = [beginner_profile, intermediate_profile]
        
        # 3. Test recommendation engine
        print("\n3. Testing recommendation engine...")
        engine = RecommendationEngine()
        engine.fit(courses, user_histories=[])
        
        for i, profile in enumerate(profiles, 1):
            print(f"\n   Profile {i}: {profile.experience_level} {profile.target_role}")
            print(f"   Current skills: {', '.join(profile.current_skills)}")
            print(f"   Learning goals: {', '.join(profile.learning_goals)}")
            
            # Get recommendations
            recommendations = engine.recommend_courses(profile, courses, top_k=5)
            print(f"   ✅ Generated {len(recommendations)} recommendations")
            
            for j, rec in enumerate(recommendations, 1):
                course = next((c for c in courses if c.course_id == rec.course_id), None)
                if course:
                    print(f"      {j}. {course.title} (score: {rec.score:.3f})")
            
            # Test learning path
            learning_path = engine.build_learning_path(profile, courses, top_k=5)
            print(f"   ✅ Learning path with {len(learning_path.steps)} steps")
            
            for step in learning_path.steps:
                print(f"      Step {step['order']}: {step['step_name']} ({step['estimated_weeks']} weeks)")
                print(f"         Skills: {', '.join(step['skills_learned'])}")
            
            # Test skill gap analysis
            skill_gaps = engine.analyze_skill_gaps(profile)
            missing_skills = skill_gaps.get('missing_skills', [])
            print(f"   ✅ Missing skills: {', '.join(missing_skills)}")
        
        # 4. Test with different queries
        print("\n4. Testing with different search queries...")
        queries = ["machine learning", "python", "data science", "deep learning"]
        
        for query in queries:
            print(f"\n   Query: '{query}'")
            filtered_courses = [c for c in courses if query.lower() in c.title.lower() or query.lower() in c.description.lower()]
            print(f"   Found {len(filtered_courses)} matching courses")
            
            if filtered_courses:
                # Test recommendations with filtered courses
                recs = engine.recommend_courses(beginner_profile, filtered_courses, top_k=3)
                print(f"   Generated {len(recs)} recommendations")
        
        print("\n🎉 End-to-end test completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Error during end-to-end test: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_performance():
    """Test performance with larger dataset"""
    print("\n⚡ Testing Performance...")
    
    try:
        # Load all courses
        csv_path = os.path.join(PROJECT_ROOT, "data", "raw", "sample_courses.csv")
        csv_loader = CSVCourseLoader(csv_path)
        courses = csv_loader.load()  # Load all courses
        
        print(f"   Loaded {len(courses)} courses")
        
        # Test recommendation speed
        import time
        engine = RecommendationEngine()
        engine.fit(courses, user_histories=[])
        
        profile = UserProfile(
            user_id="perf_test",
            current_skills=["python", "statistics"],
            target_role="data_scientist",
            experience_level="intermediate",
            learning_goals=["machine learning"]
        )
        
        start_time = time.time()
        recommendations = engine.recommend_courses(profile, courses, top_k=10)
        end_time = time.time()
        
        print(f"   ✅ Generated {len(recommendations)} recommendations in {end_time - start_time:.3f} seconds")
        
        # Test learning path generation
        start_time = time.time()
        learning_path = engine.build_learning_path(profile, courses, top_k=10)
        end_time = time.time()
        
        print(f"   ✅ Generated learning path in {end_time - start_time:.3f} seconds")
        
        return True
        
    except Exception as e:
        print(f"❌ Performance test failed: {e}")
        return False

if __name__ == "__main__":
    import os
    
    print("🧪 Learning Path Recommender - End-to-End Test")
    print("=" * 60)
    
    success = test_end_to_end()
    success &= test_performance()
    
    if success:
        print("\n✅ All end-to-end tests passed!")
        print("🚀 The Learning Path Recommender is ready to use!")
    else:
        print("\n❌ Some tests failed. Check the errors above.")
        sys.exit(1)



