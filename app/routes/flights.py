from fastapi import APIRouter, HTTPException, Query
from typing import List, Dict
from typing import Optional, List
from app.models.flights import Flight

from app.services.flight_services import (
    add_flight,
    get_all_flights,
    get_flight_by_id,
    search_flights,
    update_flight,
    delete_flight
)

router = APIRouter(tags=["Flights"])


@router.post("/flights", response_model=Dict)
def create_flight(flight: Flight):
    try:
        flight_id = add_flight(flight)
        return {"message": "Flight added successfully", "flight_id": flight_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {e}")

@router.get("/flights", response_model=List[Dict])
def read_flights():
    try:
        return get_all_flights()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {e}")


@router.get("/flights/{flight_id}", response_model=Dict)
def read_flight(flight_id: str):
    flight = get_flight_by_id(flight_id)
    if not flight:
        raise HTTPException(status_code=404, detail="Flight not found or invalid ID")
    return flight


@router.put("/flights/{flight_id}", response_model=Dict)
def edit_flight(flight_id: str, flight: Flight):
    ok = update_flight(flight_id, flight)
    if not ok:
        raise HTTPException(status_code=404, detail="Flight not found")
    return {"message": "Flight updated successfully"}


@router.delete("/flights/{flight_id}", response_model=Dict)
def remove_flight(flight_id: str):
    ok = delete_flight(flight_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Flight not found")
    return {"message": "Flight deleted successfully"}

@router.get("/search", response_model=List[dict])
def search(
    q: Optional[str] = Query(None, description="Free text search"),
    route: Optional[str] = Query(None, description="Flight route (e.g., ISB-LHR)"),
    airline: Optional[str] = Query(None, description="Airline name"),
    flight_date: Optional[str] = Query(None, description="Exact flight date (YYYY-MM-DD)"),
    
    top_k: int = Query(10, ge=1, le=50, description="Maximum number of results to return"),
    fuzzy_airline: bool = Query(True, description="Use fuzzy matching for airline")
):
    try:
       
        q = q.strip() if q else None
        route = route.strip().upper() if route else None
        airline = airline.strip() if airline else None
        flight_date = flight_date.strip() if flight_date else None
       

        results = search_flights(
            q=q,
            route=route,
            airline=airline,
            flight_date=flight_date,
           
            top_k=top_k,
            fuzzy_airline=fuzzy_airline
        )

        return results

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))