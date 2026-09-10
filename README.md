# ✈️ Flight Price Tracker

A FastAPI-based backend system for tracking flight ticket prices over time, storing flight data in MongoDB, and providing intelligent hybrid search across routes, airlines, and flight dates.

The project combines **exact matching, fuzzy airline matching, and BM25 ranking** to return relevant flight results. It also maintains a JSON dataset and synchronizes it with MongoDB.

---

## 📌 Project Overview

Flight Price Tracker is a backend-focused flight management and search system designed to:

- Store and manage flight information
- Track historical ticket prices
- Automatically update simulated price history according to a tracking interval
- Synchronize `flights.json` with MongoDB
- Search flights using route, airline, date, or free-text queries
- Rank search results using a hybrid scoring approach
- Provide REST APIs for complete flight CRUD operations

---

## 🏗️ System Architecture

```text
                    ┌─────────────────────────┐
                    │       Client / User      │
                    │  API Client / Swagger UI │
                    └────────────┬────────────┘
                                 │ HTTP Requests
                                 ▼
                    ┌─────────────────────────┐
                    │       FastAPI App       │
                    │       app/main.py       │
                    └────────────┬────────────┘
                                 │
                  ┌──────────────┴──────────────┐
                  ▼                             ▼
       ┌────────────────────┐         ┌────────────────────┐
       │  Flight API Routes │         │ Startup Data Sync  │
       │  app/routes/       │         │ JSON → MongoDB     │
       └─────────┬──────────┘         └─────────┬──────────┘
                 │                              │
                 ▼                              ▼
       ┌────────────────────┐         ┌────────────────────┐
       │ Flight Services    │────────▶│     MongoDB        │
       │ CRUD + Hybrid      │         │    flight_db       │
       │ Search             │         │     flights        │
       └─────────┬──────────┘         └────────────────────┘
                 │
        ┌────────┴─────────┐
        ▼                  ▼
 ┌───────────────┐  ┌────────────────┐
 │ Exact Matching│  │  BM25 Ranking  │
 │ + Route/Date  │  │ Free-text      │
 └───────────────┘  └────────────────┘
        │                  │
        └────────┬─────────┘
                 ▼
        ┌────────────────────┐
        │ Fuzzy Airline      │
        │ Matching           │
        │ (fuzzywuzzy)       │
        └─────────┬──────────┘
                  ▼
           Ranked Results

Dataset:
`dataset/flights.json` ⇄ MongoDB
```

---

## 🔄 Request & Data Flow

### Flight CRUD Flow

```text
Client
  ↓
POST /flights
  ↓
Pydantic Flight Validation
  ↓
Flight Service
  ↓
MongoDB + flights.json
```

### Hybrid Search Flow

```text
Search Request
      ↓
Normalize Query Parameters
      ↓
Route / Airline / Date Filtering
      ↓
Candidate Flights
      ↓
Exact Match Score
      +
Fuzzy Airline Score
      +
BM25 Free-text Score
      ↓
Hybrid Ranking
      ↓
Top-K Flight Results
```

---

## 🚀 Features

### 1. Flight CRUD APIs

Supports:

- Add a flight
- Get all flights
- Get a flight by ID
- Update a flight
- Delete a flight

### 2. Flight Price Tracking

Each flight maintains a `price_history` containing historical prices and dates. The tracking service generates the next price according to the configured interval and maintains the history until the flight date.

> Note: The current implementation uses simulated price changes for demonstration/testing rather than a live airline or booking-provider price API.

### 3. Hybrid Search

The search engine combines multiple techniques:

- **Exact matching** for route and date
- **Fuzzy matching** for airline names using `fuzzywuzzy`
- **BM25 ranking** for free-text relevance using `rank_bm25`
- Top-K result limiting

This makes the search more tolerant of variations in airline names and more useful than simple exact filtering.

### 4. JSON + MongoDB Synchronization

The project maintains flight data in:

```text
dataset/flights.json
```

and synchronizes it with the MongoDB `flights` collection. The application performs synchronization during startup and when flight records are modified.

### 5. Pydantic Validation

Flight input is validated using Pydantic models. Dates must follow:

```text
YYYY-MM-DD
```

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming language |
| FastAPI | REST API framework |
| Uvicorn | ASGI server |
| MongoDB | Flight data storage |
| PyMongo | MongoDB integration |
| Pydantic | Request/data validation |
| BM25 (`rank_bm25`) | Text relevance ranking |
| FuzzyWuzzy | Fuzzy airline matching |
| NumPy | Search score processing |
| JSON | Local dataset and synchronization |

---

## 📁 Project Structure

```text
flight-price-tracker/
│
├── app/
│   ├── main.py                    # FastAPI application + startup sync
│   ├── config.py                  # MongoDB configuration
│   │
│   ├── models/
│   │   └── flights.py             # Pydantic Flight and PriceEntry models
│   │
│   ├── routes/
│   │   └── flights.py             # Flight CRUD + search endpoints
│   │
│   └── services/
│       ├── flight_services.py     # CRUD, synchronization and hybrid search
│       └── price_tracker.py        # Price history update logic
│
├── dataset/
│   └── flights.json               # Flight dataset + price history
│
├── .gitignore
└── README.md
```

---

## ⚙️ Requirements

- Python 3.9+
- MongoDB running locally or a reachable MongoDB instance
- pip

---

## 🔧 Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/SairaSaeed824/flight-price-tracker.git
cd flight-price-tracker
```

### 2. Create a virtual environment

Windows:

```bash
python -m venv venv
venv\Scripts\activate
```

macOS/Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install fastapi uvicorn pymongo pydantic rank-bm25 fuzzywuzzy numpy python-Levenshtein
```

If you maintain a `requirements.txt`, the same dependencies can be installed with:

```bash
pip install -r requirements.txt
```

### 4. Configure MongoDB

The current configuration uses:

```text
mongodb://localhost:27017/
```

and the database:

```text
flight_db
```

Make sure MongoDB is running before starting the application.

For production, move the MongoDB connection string into an environment variable instead of hard-coding it in `app/config.py`.

### 5. Start the API

From the repository root:

```bash
uvicorn app.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

---

## 📚 API Documentation

FastAPI automatically provides interactive API documentation.

Swagger UI:

```text
http://127.0.0.1:8000/docs
```

ReDoc:

```text
http://127.0.0.1:8000/redoc
```

---

## 🔌 API Endpoints

### Create Flight

```http
POST /flights
```

Example request:

```json
{
  "route": "LHE-BKK",
  "airline": "Emirates",
  "flight_date": "2026-01-01",
  "tracking_start": "2025-07-01",
  "interval": "weekly",
  "price_history": [
    {
      "date": "2025-07-01",
      "price": 650
    }
  ]
}
```

### Get All Flights

```http
GET /flights
```

### Get Flight by ID

```http
GET /flights/{flight_id}
```

### Update Flight

```http
PUT /flights/{flight_id}
```

### Delete Flight

```http
DELETE /flights/{flight_id}
```

### Search Flights

```http
GET /search
```

Supported query parameters:

| Parameter | Description |
|---|---|
| `q` | Free-text search query |
| `route` | Flight route, e.g. `ISB-LHR` |
| `airline` | Airline name |
| `flight_date` | Exact date in `YYYY-MM-DD` format |
| `top_k` | Maximum results, 1–50 |
| `fuzzy_airline` | Enable/disable fuzzy airline matching |

Example:

```text
/search?q=Emirates&route=LHE-BKK&top_k=10
```

Another example:

```text
/search?airline=Emirats&fuzzy_airline=true
```

The fuzzy search can help match misspelled or slightly different airline names.

---

## 🧠 Hybrid Search Algorithm

The search service first builds a set of candidate flights using available filters. It then calculates multiple signals.

### Exact Match Score

Route and flight date matches contribute to the exact-match score.

### Fuzzy Airline Score

When enabled, the airline query is compared with stored airline names using fuzzy string matching.

### BM25 Score

For free-text queries, BM25 evaluates relevance against a corpus containing flight routes and airline names.

### Final Hybrid Score

The implementation combines the scores approximately as:

```text
Hybrid Score = 0.7 × Exact Score + 0.3 × BM25 Score
```

The final results are sorted by hybrid score and limited using `top_k`.

---

## 💾 Data Model

A flight record contains:

```text
Flight
├── _id
├── route
├── airline
├── flight_date
├── tracking_start
├── interval
└── price_history[]
       ├── date
       └── price
```

Example:

```json
{
  "route": "LHE-BKK",
  "airline": "Emirates",
  "flight_date": "2026-01-01",
  "tracking_start": "2025-07-01",
  "interval": "weekly",
  "price_history": [
    {
      "date": "2025-07-01",
      "price": 650
    },
    {
      "date": "2025-07-08",
      "price": 645
    }
  ]
}
```

---

## 🔁 Price Tracking Logic

The price tracker:

1. Reads the existing price history.
2. Finds the latest tracked date and price.
3. Determines the next tracking date from the configured interval.
4. Generates a simulated price change.
5. Continues until the flight date is reached.
6. Saves the updated price history.

Currently, price changes are simulated within a small random range for demonstration purposes. A production version could replace this component with a real flight-price provider or airline/booking API.

---

## 🧪 Example Search Scenarios

### Search by route

```text
GET /search?route=LHE-BKK
```

### Search by airline

```text
GET /search?airline=Emirates
```

### Search by flight date

```text
GET /search?flight_date=2026-01-01
```

### Free-text search

```text
GET /search?q=Emirates LHE-BKK
```

### Combined search

```text
GET /search?q=Emirates&route=LHE-BKK&flight_date=2026-01-01&top_k=5
```

---

## 🔐 Production Improvements

For a production deployment, the following improvements are recommended:

- Move `MONGO_URI` to environment variables
- Add authentication and authorization
- Add structured logging
- Add automated tests
- Add pagination for large flight collections
- Add database indexes for route, airline, and flight date
- Replace simulated prices with a real flight-price API
- Add scheduled/background price collection
- Add API rate limiting
- Add Docker configuration
- Add CI/CD with GitHub Actions
- Add monitoring and error tracking

---

## 🎯 Use Cases

This project can be extended for:

- Flight price monitoring
- Travel search applications
- Price-history analysis
- Airline comparison
- Route-based flight discovery
- Personalized travel alerts
- Cheapest-flight recommendation systems

---

## 👩‍💻 Author

**Saira Saeed**

BS Computer Science | Backend & Full-Stack Development

---

## 📄 License

This project is intended for educational, portfolio, and demonstration purposes.
