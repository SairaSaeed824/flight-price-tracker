import json
from datetime import datetime, timedelta
import random


json_path = "dataset/flights.json"


with open(json_path, "r") as f:
    flights = json.load(f)

def simulate_price(last_price):
 
    change = random.randint(-5, 5)  
    return max(50, last_price + change)  

def update_prices(flights):
    updated_count = 0

    for flight in flights:
        flight_date = datetime.strptime(flight["flight_date"], "%Y-%m-%d").date()

        interval = flight.get("interval", "weekly").lower().replace(" ", "")
        interval_days = 7 if interval == "weekly" else int(interval.replace("days", "")) if "days" in interval else 7

     
        if flight.get("price_history"):
            last_entry = flight["price_history"][-1]
            last_date = datetime.strptime(last_entry["date"], "%Y-%m-%d").date()
            last_price = last_entry["price"]
        else:
            last_date = datetime.strptime(flight["tracking_start"], "%Y-%m-%d").date()
            last_price = random.randint(300, 1000)
            flight["price_history"] = []

        while True:
            next_date = last_date + timedelta(days=interval_days)
            if next_date > flight_date:
                break

            next_price = simulate_price(last_price)
            flight["price_history"].append({
                "date": next_date.strftime("%Y-%m-%d"),
                "price": next_price
            })

            last_date = next_date
            last_price = next_price

        updated_count += 1

    print(f"Flight prices updated successfully for {updated_count} flights!")

update_prices(flights)

with open(json_path, "w") as f:
    json.dump(flights, f, indent=2)

