
from pymongo import MongoClient

try:
    client = MongoClient(
        "mongodb://localhost:27017/",
        serverSelectionTimeoutMS=5000
    )

    client.admin.command("ping")

    print("MongoDB connection successful!")
    print("MongoDB is running.")

    client.close()

except Exception as error:
    print("MongoDB connection failed!")
    print(error)
