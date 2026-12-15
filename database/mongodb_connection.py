
from pymongo import MongoClient

MONGO_URI = "mongodb://localhost:27017/"
DATABASE_NAME = "agentic_rag"


def get_mongodb_client():
    return MongoClient(
        MONGO_URI,
        serverSelectionTimeoutMS=5000
    )


def get_mongodb_database():
    client = get_mongodb_client()
    return client, client[DATABASE_NAME]
