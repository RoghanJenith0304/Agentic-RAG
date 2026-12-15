
from database.mongodb_connection import get_mongodb_database


def initialize_mongodb():
    client, db = get_mongodb_database()

    try:
        collection = db["products"]

        if collection.count_documents({}) == 0:
            products = [
                {
                    "name": "Gaming Laptop",
                    "category": "Electronics",
                    "price": 75000,
                    "stock": 12
                },
                {
                    "name": "Mechanical Keyboard",
                    "category": "Accessories",
                    "price": 4500,
                    "stock": 25
                },
                {
                    "name": "Gaming Mouse",
                    "category": "Accessories",
                    "price": 1800,
                    "stock": 40
                },
                {
                    "name": "Monitor",
                    "category": "Electronics",
                    "price": 15000,
                    "stock": 8
                },
                {
                    "name": "Headphones",
                    "category": "Audio",
                    "price": 3200,
                    "stock": 18
                }
            ]

            collection.insert_many(products)

            print("Sample products inserted!")

        else:
            print("Products already exist. Skipping insertion.")

        print("MongoDB database initialized!")
        print("Database: agentic_rag")
        print("Collection: products")
        print("Total products:", collection.count_documents({}))

    finally:
        client.close()


if __name__ == "__main__":
    initialize_mongodb()
