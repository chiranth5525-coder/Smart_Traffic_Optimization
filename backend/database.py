
from pathlib import Path
from datetime import datetime, timezone

from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    Float,
    String,
    DateTime
)

from sqlalchemy.orm import (
    declarative_base,
    sessionmaker
)


BASE_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

DB_PATH = DATA_DIR / "traffic.db"

DATABASE_URL = f"sqlite:///{DB_PATH.as_posix()}"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


def current_time():
    return datetime.now(timezone.utc).replace(tzinfo=None)


# Traffic search history
class TrafficHistory(Base):

    __tablename__ = "traffic_history"

    id = Column(Integer, primary_key=True)

    street_name = Column(String, nullable=False)
    address = Column(String)

    latitude = Column(Float)
    longitude = Column(Float)

    current_speed = Column(Float)
    free_flow_speed = Column(Float)

    congestion = Column(Float)
    traffic_category = Column(String)

    temperature = Column(Float)
    weather_condition = Column(String)

    predicted_congestion = Column(Float)

    created_at = Column(
        DateTime,
        default=current_time
    )


# Route recommendation history
class RouteHistory(Base):

    __tablename__ = "route_history"

    id = Column(Integer, primary_key=True)

    source = Column(String, nullable=False)
    destination = Column(String, nullable=False)

    distance_km = Column(Float)

    travel_time_seconds = Column(Integer)
    traffic_delay_seconds = Column(Integer)

    traffic_category = Column(String)

    recommended_route_id = Column(Integer)

    created_at = Column(
        DateTime,
        default=current_time
    )


# Signal optimization history
class SignalHistory(Base):

    __tablename__ = "signal_history"

    id = Column(Integer, primary_key=True)

    intersection_name = Column(String)

    north_south_demand = Column(Float)
    east_west_demand = Column(Float)

    north_south_green = Column(Integer)
    east_west_green = Column(Integer)

    cycle_time = Column(Integer)

    controller = Column(String)

    created_at = Column(
        DateTime,
        default=current_time
    )


# Create database tables
def init_db():

    Base.metadata.create_all(bind=engine)


# Database session for FastAPI
def get_db():

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()


if __name__ == "__main__":

    init_db()

    print("===== DATABASE INITIALIZED =====")

    print("Database:", DB_PATH)

    print("\nTables created:")

    for table_name in Base.metadata.tables:
        print("-", table_name)

    print("\nDatabase setup completed successfully.")
