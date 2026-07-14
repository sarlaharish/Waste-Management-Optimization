import os
from datetime import datetime, timezone
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

# Determine Database URL. If DATABASE_URL is postgresql, use it. Otherwise, default to SQLite.
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./waste_management.db")
# For SQLite, we need connect_args={"check_same_thread": False}
if DATABASE_URL.startswith("sqlite"):
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
else:
    engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Models
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    password = Column(String, nullable=False)  # Stored in plaintext for simple demo credential matching
    name = Column(String, nullable=False)
    role = Column(String, nullable=False)  # 'citizen', 'driver', 'admin'
    mobile = Column(String, nullable=False)
    region = Column(String, nullable=False)
    points = Column(Integer, default=0)    # Reward points for citizens

    reports_created = relationship("Report", foreign_keys="Report.citizen_id", back_populates="citizen")
    reports_assigned = relationship("Report", foreign_keys="Report.driver_id", back_populates="driver")

class Report(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    category = Column(String, nullable=False)  # 'organic', 'recyclable', 'hazardous', 'general'
    quantity = Column(Integer, nullable=False)  # in kg
    location = Column(String, nullable=False)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    citizen_name = Column(String, nullable=False)
    
    citizen_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    driver_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    driver_name = Column(String, nullable=True)
    
    status = Column(String, default="submitted")  # 'submitted', 'assigned', 'in-transit', 'collected'
    priority_score = Column(Integer, default=50)   # AI prioritized
    ai_window = Column(String, nullable=True)      # e.g., "08:00 - 11:00"
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    driver_notes = Column(String, nullable=True)
    proof_photo_url = Column(String, nullable=True)

    citizen = relationship("User", foreign_keys=[citizen_id], back_populates="reports_created")
    driver = relationship("User", foreign_keys=[driver_id], back_populates="reports_assigned")

class SmartBin(Base):
    __tablename__ = "smart_bins"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    location = Column(String, nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    category = Column(String, nullable=False)  # 'organic', 'recyclable', 'hazardous', 'general'
    fill_level = Column(Integer, default=0)    # 0 to 100 percentage
    battery_level = Column(Integer, default=100) # 0 to 100 percentage
    status = Column(String, default="healthy")  # 'healthy', 'needs_attention', 'overflowing'
    last_ping = Column(DateTime, default=datetime.utcnow)

# DB Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Database Seeding
def init_db():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        # Check if users already exist
        if db.query(User).count() == 0:
            # Seed Demo Users
            users = [
                User(username="john", password="citizen123", name="John Carter", role="citizen", mobile="+1 555 0101", region="Downtown District", points=1240),
                User(username="maria", password="driver123", name="Maria Lopez", role="driver", mobile="+1 555 0198", region="North Fleet", points=0),
                User(username="admin", password="admin123", name="Ava Chen", role="admin", mobile="+1 555 0144", region="City Operations", points=0),
            ]
            for user in users:
                db.add(user)
            db.commit()

            # Seed Smart Bins
            bins = [
                SmartBin(name="Bin-DT-101", location="Downtown Plaza", latitude=37.7749, longitude=-122.4194, category="recyclable", fill_level=85, status="needs_attention"),
                SmartBin(name="Bin-DT-102", location="Financial Central", latitude=37.7801, longitude=-122.4120, category="organic", fill_level=95, status="overflowing"),
                SmartBin(name="Bin-NM-201", location="North Market Main", latitude=37.7892, longitude=-122.4012, category="general", fill_level=30, status="healthy"),
                SmartBin(name="Bin-NM-202", location="North Market East", latitude=37.7850, longitude=-122.4035, category="recyclable", fill_level=45, status="healthy"),
                SmartBin(name="Bin-HB-301", location="Harbor Boulevard", latitude=37.8080, longitude=-122.4175, category="hazardous", fill_level=12, status="healthy"),
                SmartBin(name="Bin-CS-401", location="Central Transit Hub", latitude=37.7699, longitude=-122.4468, category="general", fill_level=92, status="overflowing"),
            ]
            for bin in bins:
                db.add(bin)
            db.commit()

            # Seed Initial Reports
            john_user = db.query(User).filter_by(username="john").first()
            maria_user = db.query(User).filter_by(username="maria").first()
            
            reports = [
                Report(
                    title="Organic waste pickup",
                    category="organic",
                    quantity=5,
                    location="Downtown District - 42 Elm St",
                    latitude=37.7758,
                    longitude=-122.4180,
                    citizen_name="John Carter",
                    citizen_id=john_user.id,
                    driver_id=maria_user.id,
                    driver_name="Maria Lopez",
                    status="assigned",
                    priority_score=50,
                    ai_window="06:00-09:00",
                ),
                Report(
                    title="Bulk cardboard dumping",
                    category="recyclable",
                    quantity=18,
                    location="North Market - Alleyway 3",
                    latitude=37.7880,
                    longitude=-122.4020,
                    citizen_name="John Carter",
                    citizen_id=john_user.id,
                    status="submitted",
                    priority_score=76,
                    ai_window="10:00-13:00",
                ),
                Report(
                    title="Electronic waste collection",
                    category="hazardous",
                    quantity=2,
                    location="Harbor Marina Shop",
                    latitude=37.8060,
                    longitude=-122.4150,
                    citizen_name="Alice Smith",
                    status="submitted",
                    priority_score=44,
                    ai_window="14:00-16:00",
                )
            ]
            for r in reports:
                db.add(r)
            db.commit()
    finally:
        db.close()
