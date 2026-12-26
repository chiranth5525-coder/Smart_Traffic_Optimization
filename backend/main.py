
import sys
import logging

from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field


# Project directories
BASE_DIR = Path(__file__).resolve().parents[1]

SIMULATION_DIR = BASE_DIR / "simulation"

sys.path.insert(0, str(SIMULATION_DIR))


# Import existing services
from street_search import search_street

from automatic_prediction import (
    get_smart_traffic_report
)

from smart_routing import get_smart_routes

from prediction_service import (
    get_supported_locations
)

from analytics_service import (
    get_traffic_analytics
)

from combined_hotspot_service import (
    get_combined_hotspot_report
)

from genetic_algorithm import (
    optimize_signal_timing
)

from database import init_db

from history_service import (
    save_traffic_history,
    save_route_history,
    save_signal_history,
    get_all_history
)


logger = logging.getLogger(__name__)


# Initialize database at startup
@asynccontextmanager
async def lifespan(app: FastAPI):

    init_db()

    print("Database initialized.")
    print("Smart Traffic Backend started.")

    yield


# Create FastAPI application
app = FastAPI(

    title="Smart Traffic Optimization API",

    description=(
        "Machine Learning-Based Traffic Flow "
        "Optimization in Smart Cities"
    ),

    version="1.0.0",

    lifespan=lifespan
)


# Allow local React frontend
app.add_middleware(

    CORSMiddleware,

    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000"
    ],

    allow_credentials=False,

    allow_methods=["*"],

    allow_headers=["*"]
)


# Request models
class TrafficRequest(BaseModel):

    selected: dict


class RouteRequest(BaseModel):

    source: dict

    destination: dict


class SignalRequest(BaseModel):

    intersection_name: str = Field(
        default="Simulated Intersection",
        max_length=150
    )

    north_south_demand: float = Field(
        ge=0,
        le=1000,
        allow_inf_nan=False
    )

    east_west_demand: float = Field(
        ge=0,
        le=1000,
        allow_inf_nan=False
    )


# Validate selected location
def validate_location(selected):

    try:

        position = selected["position"]

        latitude = float(position["lat"])

        longitude = float(position["lon"])

    except (KeyError, TypeError, ValueError):

        raise HTTPException(

            status_code=400,

            detail="Invalid selected location."
        )

    # Broad Bengaluru region boundary
    if not (

        12.5 <= latitude <= 13.5

        and 77.0 <= longitude <= 78.2
    ):

        raise HTTPException(

            status_code=400,

            detail="Select a location in Bengaluru."
        )


# Check service response
def check_service_response(result):

    if not isinstance(result, dict):

        raise HTTPException(

            status_code=502,

            detail="Invalid service response."
        )

    if result.get("error"):

        raise HTTPException(

            status_code=502,

            detail="Traffic service temporarily unavailable."
        )

    return result


# Save history without interrupting
# successful traffic or route requests
def store_history(function, *args):

    try:

        record = function(*args)

        return {

            "saved": record is not None,

            "record_id": (
                record.get("id")
                if record else None
            )
        }

    except Exception:

        logger.exception("History storage failed")

        return {

            "saved": False,

            "record_id": None
        }


# Home endpoint
@app.get("/")
def home():

    return {

        "project": "Smart Traffic Optimization",

        "status": "Running",

        "city": "Bengaluru",

        "version": "1.0.0"
    }


# Street search
@app.get("/api/search")
def street_search(

    q: str = Query(
        min_length=2,
        max_length=150
    )
):

    results = search_street(q.strip())

    return {

        "query": q,

        "total_results": len(results),

        "results": results
    }


# Live traffic, weather and prediction
@app.post("/api/traffic")
def traffic_report(request: TrafficRequest):

    validate_location(request.selected)

    report = get_smart_traffic_report(
        request.selected
    )

    check_service_response(report)

    report["history"] = store_history(

        save_traffic_history,

        report
    )

    return report


# Best route recommendation
@app.post("/api/routes")
def route_recommendation(request: RouteRequest):

    validate_location(request.source)

    validate_location(request.destination)

    source_position = request.source["position"]

    destination_position = (
        request.destination["position"]
    )

    if (

        float(source_position["lat"])
        == float(destination_position["lat"])

        and

        float(source_position["lon"])
        == float(destination_position["lon"])
    ):

        raise HTTPException(

            status_code=400,

            detail=(
                "Source and destination "
                "must be different."
            )
        )

    report = get_smart_routes(

        request.source,

        request.destination
    )

    check_service_response(report)

    if not report.get("routes"):

        raise HTTPException(

            status_code=404,

            detail="No routes found."
        )

    report["history"] = store_history(

        save_route_history,

        report
    )

    return report


# Live and historical traffic hotspots
@app.get("/api/hotspots")
def traffic_hotspots():

    report = get_combined_hotspot_report()

    return check_service_response(report)


# Historical traffic analytics
@app.get("/api/analytics")
def traffic_analytics():

    report = get_traffic_analytics()

    return check_service_response(report)


# Locations supported by ML dataset
@app.get("/api/locations")
def supported_locations():

    return {

        "locations": get_supported_locations()
    }


# Genetic Algorithm signal optimization
@app.post("/api/signals/optimize")
def optimize_signals(request: SignalRequest):

    result = optimize_signal_timing(

        request.north_south_demand,

        request.east_west_demand
    )

    history = store_history(

        save_signal_history,

        request.intersection_name,

        result
    )

    # Return only essential signal information
    # Performance analysis stays outside frontend
    return {

        "intersection_name":
            request.intersection_name,

        "controller":
            result["algorithm"],

        "north_south_demand":
            request.north_south_demand,

        "east_west_demand":
            request.east_west_demand,

        "signal_plan":
            result["signal_plan"],

        "constraints_passed":
            result["constraints_passed"],

        "history": history,

        "mode": "Mathematical Simulation",

        "warning": (

            "Signal timings are based on supplied "

            "traffic demand and a mathematical "

            "queue model. No real traffic signals "

            "are controlled."
        )
    }


# Retrieve saved history
@app.get("/api/history")
def history(

    limit: int = Query(
        default=20,
        ge=1,
        le=100
    )
):

    return get_all_history(limit)
