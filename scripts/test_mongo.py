import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()
uri = os.getenv('MONGODB_URI', 'mongodb://localhost:27017')
db = os.getenv('MONGODB_DB', 'recommender')

client = MongoClient(uri, serverSelectionTimeoutMS=2000)
try:
    client.admin.command('ping')
    print('MongoDB connection OK:', uri)
    print('Database:', db)
except Exception as e:
    print('MongoDB connection failed:', e)
    raise SystemExit(1)
