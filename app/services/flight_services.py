
from pathlib import Path
import json
from typing import Dict, List, Optional
from bson import ObjectId
from pymongo.errors import PyMongoError
from app.config import db
from app.models.flights import Flight
import re
import numpy as np
from rank_bm25 import BM25Okapi
from fuzzywuzzy import fuzz 

COLLECTION_NAME = "flights"
flights_col = db[COLLECTION_NAME]

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATASET_PATH = PROJECT_ROOT.parent / "dataset" / "flights.json"


def sync_json_and_db():
    """Sync flights.json with MongoDB; updates price_history and adds new flights."""
    try:
        if not DATASET_PATH.exists():
            DATASET_PATH.parent.mkdir(parents=True, exist_ok=True)
            with open(DATASET_PATH, "w", encoding="utf-8") as f:
                json.dump([], f, indent=2, ensure_ascii=False)

        with open(DATASET_PATH, "r", encoding="utf-8") as f:
            flights_data = json.load(f)

        if not isinstance(flights_data, list):
            raise Exception("dataset/flights.json must contain a list of flights")

        for flight in flights_data:
            route = flight.get("route")
            flight_date = flight.get("flight_date")
            if not route or not flight_date:
                continue

            existing = flights_col.find_one({"route": route, "flight_date": flight_date})
            if existing:
                flights_col.update_one(
                    {"_id": existing["_id"]},
                    {"$set": {"price_history": flight.get("price_history", [])}}
                )
                flight["_id"] = str(existing["_id"])
            else:
                result = flights_col.insert_one(flight)
                flight["_id"] = str(result.inserted_id)

        with open(DATASET_PATH, "w", encoding="utf-8") as f:
            json.dump(flights_data, f, indent=2, ensure_ascii=False)

    except Exception as e:
        raise Exception(f"Failed to sync JSON and DB: {e}")



def add_flight(flight: Flight) -> str:
    """Add a new flight; returns flight_id and sync JSON + DB."""
    try:
        flight_dict = flight.model_dump(exclude={"id"}, exclude_none=True)

        flights_data = []
        if DATASET_PATH.exists():
            with open(DATASET_PATH, "r", encoding="utf-8") as f:
                flights_data = json.load(f)

        for f in flights_data:
            if f["route"] == flight_dict["route"] and f["flight_date"] == flight_dict["flight_date"]:
                sync_json_and_db()
                return f.get("_id") 


        flights_data.append(flight_dict)

        with open(DATASET_PATH, "w", encoding="utf-8") as f:
            json.dump(flights_data, f, indent=2, ensure_ascii=False)

        sync_json_and_db()

       
        with open(DATASET_PATH, "r", encoding="utf-8") as f:
            updated_flights = json.load(f)
        for f in updated_flights:
            if f["route"] == flight_dict["route"] and f["flight_date"] == flight_dict["flight_date"]:
                return f["_id"]

        return None  
    except Exception as e:
        raise Exception(f"Failed to add flight: {e}")


def get_all_flights() -> List[Dict]:
    try:
        flights = list(flights_col.find())
        for f in flights:
            f["_id"] = str(f["_id"])
        return flights
    except PyMongoError as e:
        raise Exception(f"Database read failed: {e}")


def get_flight_by_id(flight_id: str) -> Optional[Dict]:
    if not ObjectId.is_valid(flight_id):
        return None
    try:
        doc = flights_col.find_one({"_id": ObjectId(flight_id)})
        if not doc:
            return None
        doc["_id"] = str(doc["_id"])
        return doc
    except PyMongoError as e:
        raise Exception(f"Database read failed: {e}")


def update_flight(flight_id: str, flight: Flight) -> bool:
    if not ObjectId.is_valid(flight_id):
        return False
    try:
        flight_dict = flight.model_dump(exclude={"id"}, exclude_none=True)
        result = flights_col.update_one({"_id": ObjectId(flight_id)}, {"$set": flight_dict})
        ok = result.matched_count > 0
        if ok:
            sync_json_and_db()
        return ok
    except PyMongoError as e:
        raise Exception(f"Database update failed: {e}")


def delete_flight(flight_id: str) -> bool:
    if not ObjectId.is_valid(flight_id):
        return False
    try:
       
        result = flights_col.delete_one({"_id": ObjectId(flight_id)})
        if result.deleted_count == 0:
            return False

        
        if DATASET_PATH.exists():
            with open(DATASET_PATH, "r", encoding="utf-8") as f:
                flights_data = json.load(f)

           
            flights_data = [f for f in flights_data if str(f.get("_id")) != flight_id]

       
            with open(DATASET_PATH, "w", encoding="utf-8") as f:
                json.dump(flights_data, f, indent=2, ensure_ascii=False)

        return True

    except Exception as e:
        raise Exception(f"Database delete failed: {e}")









def _norm(s: str) -> str:
    """Normalize string (strip + uppercase)."""
    return (s or "").strip().upper()




def search_flights(
    q: Optional[str] = None,
    route: Optional[str] = None,
    airline: Optional[str] = None,
    flight_date: Optional[str] = None,
    top_k: int = 10,
    fuzzy_airline: bool = True  
) -> List[Dict]:
    """
    Hybrid search: combines exact matches with BM25 free-text scoring.
    """
    try:
    
        q = (q or "").strip()
        route = _norm(route) if route else None
        airline = airline.strip() if airline else None
        flight_date = flight_date.strip() if flight_date else None

        
        db_query = {}
        if route:
            db_query["route"] = {"$regex": f"^{re.escape(route)}$", "$options": "i"}
        if airline and not fuzzy_airline:  
            db_query["airline"] = {"$regex": f"^{re.escape(airline)}$", "$options": "i"}

        
        candidates = list(flights_col.find(db_query)) if db_query else list(flights_col.find({}))
        if flight_date:
            candidates = [d for d in candidates if (d.get("flight_date") or "").strip() == flight_date]

        results = []

        if candidates:
            corpus = [f"{doc.get('route','')} {doc.get('airline','')}" for doc in candidates]
            tokenized = [c.lower().split() for c in corpus]
            bm25 = BM25Okapi(tokenized)
            tokenized_q = q.lower().split() if q else []

            for idx, doc in enumerate(candidates):
                exact_score = 0

                if route and _norm(doc.get("route")) == route:
                    exact_score += 1
                if airline:
                    if fuzzy_airline:
                        ratio = fuzz.token_sort_ratio(airline.lower(), doc.get("airline","").lower())
                        exact_score += ratio / 100  # normalize 0-1
                    else:
                        if doc.get("airline","").lower() == airline.lower():
                            exact_score += 1
                if flight_date and (doc.get("flight_date") or "").strip() == flight_date:
                    exact_score += 1

                exact_score /= 3 

                bm25_score = float(bm25.get_scores(tokenized_q)[idx]) if q else 0
                hybrid_score = (0.7 * exact_score) + (0.3 * bm25_score)

                if hybrid_score > 0:
                    doc["_id"] = str(doc["_id"])
                    doc["_hybrid_score"] = hybrid_score
                    results.append(doc)

  
            results.sort(key=lambda x: x["_hybrid_score"], reverse=True)
            return results[:top_k]

        if not candidates and q:
            all_docs = list(flights_col.find({}))
            if not all_docs:
                return []

            corpus = [f"{doc.get('route','')} {doc.get('airline','')}" for doc in all_docs]
            tokenized = [c.lower().split() for c in corpus]
            bm25 = BM25Okapi(tokenized)
            tokenized_q = q.lower().split()
            scores = bm25.get_scores(tokenized_q)
            arr = np.array(scores, dtype=float)
            idxs = arr.argsort()[::-1][:top_k]

            for i in idxs:
                if arr[i] <= 0:
                    continue
                doc = all_docs[i]
                doc["_id"] = str(doc["_id"])
                doc["_hybrid_score"] = float(arr[i])
                results.append(doc)
            return results

        return []

    except PyMongoError as e:
        raise Exception(f"Search DB error: {e}")
