import json
from config import db  

COLLECTION_NAME = "flights"
flights_col = db[COLLECTION_NAME]

with open("dataset/flights.json", "r", encoding="utf-8") as f:
    flights = json.load(f)

flights_col.delete_many({})
flights_col.insert_many(flights)

print("MongoDB seeded with sample flights.")
