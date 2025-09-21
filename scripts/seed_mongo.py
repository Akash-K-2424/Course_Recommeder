import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv('MONGODB_URI', 'mongodb://localhost:27017')
DB_NAME = os.getenv('MONGODB_DB', 'recommender')

sample_courses = [
    {
        "course_id": "sample_ml_1",
        "title": "Intro to Machine Learning",
        "description": "Learn the basics of ML",
        "platform": "coursera",
        "url": "https://example.com/ml1",
        "instructor": "Jane Doe",
        "duration_hours": 20,
        "difficulty": "beginner",
        "rating": 4.6,
        "num_reviews": 1200,
        "price": 39.0,
        "language": "English",
        "skills_taught": ["python", "machine learning"],
        "categories": ["Data Science"],
        "tags": ["ml", "intro"],
        "prerequisites": []
    },
    {
        "course_id": "sample_dl_1",
        "title": "Practical Deep Learning",
        "description": "Build neural networks",
        "platform": "udemy",
        "url": "https://example.com/dl1",
        "instructor": "John Smith",
        "duration_hours": 30,
        "difficulty": "intermediate",
        "rating": 4.7,
        "num_reviews": 980,
        "price": 59.0,
        "language": "English",
        "skills_taught": ["deep learning", "pytorch"],
        "categories": ["Machine Learning"],
        "tags": ["dl", "pytorch"],
        "prerequisites": ["machine learning"]
    }
]

def main():
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]
    courses = db['courses']
    courses.create_index('course_id', unique=True)
    for c in sample_courses:
        courses.update_one({'course_id': c['course_id']}, {'$set': c}, upsert=True)
    print(f"Seeded {len(sample_courses)} courses into {DB_NAME}.courses")

if __name__ == '__main__':
    main()
