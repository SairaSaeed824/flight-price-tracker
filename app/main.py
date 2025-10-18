
from fastapi import FastAPI
from app.routes import flights
from app.services.price_tracker import update_prices
from app.config import db  
import json
from pathlib import Path
import traceback

app = FastAPI(title="Flight Price Tracking API")
app.include_router(flights.router)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
JSON_PATH = PROJECT_ROOT / "dataset" / "flights.json"


flights_collection = db["flights"]

@app.on_event("startup")
async def startup_event():
    try:
        if not JSON_PATH.exists():
            print(f"No flights.json found at {JSON_PATH}. Skipping startup sync.")
            return

        with open(JSON_PATH, "r", encoding="utf-8") as f:
            flights_data = json.load(f)

        if not isinstance(flights_data, list):
            print(f"Expected list in {JSON_PATH}, got {type(flights_data)}. Skipping.")
            return

        update_prices(flights_data)

       
        for flight in flights_data:
            flight_copy = dict(flight)
            flight_copy.pop("_id", None) 

            flights_collection.update_one(
                {"route": flight_copy["route"], "flight_date": flight_copy["flight_date"]},
                {"$set": flight_copy},
                upsert=True
            )

           
            doc = flights_collection.find_one({
                "route": flight_copy["route"],
                "flight_date": flight_copy["flight_date"]
            })
            flight["_id"] = str(doc["_id"])

      
        with open(JSON_PATH, "w", encoding="utf-8") as f:
            json.dump(flights_data, f, indent=2, ensure_ascii=False)

        print(f"Startup: synced {len(flights_data)} flights from {JSON_PATH} into MongoDB.")

    except Exception:
        print("Error during startup_event:")
        traceback.print_exc()
