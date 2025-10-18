
from typing import List, Optional
from pydantic import BaseModel, Field, field_validator
import datetime

class PriceEntry(BaseModel):
    date: str = Field(..., example="2025-07-01")
    price: int = Field(..., example=650)

    @field_validator("date")
    def validate_date(cls, v: str) -> str:
        try:
            datetime.datetime.strptime(v, "%Y-%m-%d")
        except Exception:
            raise ValueError("date must be in YYYY-MM-DD format")
        return v

class Flight(BaseModel):
   
    id: Optional[str] = Field(default=None, alias="_id")
    route: str = Field(..., example="LHE-BKK")
    airline: str = Field(..., example="Emirates")
    flight_date: str = Field(..., example="2026-01-01")
    tracking_start: str = Field(..., example="2025-07-01")
    interval: str = Field(..., example="weekly") 
    price_history: List[PriceEntry] = Field(default_factory=list)

    @field_validator("flight_date", "tracking_start")
    def validate_dates(cls, v: str) -> str:
        try:
            datetime.datetime.strptime(v, "%Y-%m-%d")
        except Exception:
            raise ValueError("Dates must be in YYYY-MM-DD format")
        return v

    model_config = {
        "populate_by_name": True 
    }
