from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.database import get_db, Report, User
from app.schemas import ReportCreate, ReportResponse, ReportUpdateStatus, ReportAssignDriver
from app.services.ai_service import AIService
from app.services.route_service import RouteService
from typing import Optional

router = APIRouter()
ai_service = AIService()
route_service = RouteService()

@router.get("", response_model=list[ReportResponse])
def list_reports(
    role: Optional[str] = None,
    username: Optional[str] = None,
    db: Session = Depends(get_db)
) -> list[Report]:
    query = db.query(Report)
    
    if role == "citizen" and username:
        # Match by citizen's user account OR matching name
        user = db.query(User).filter_by(username=username).first()
        if user:
            query = query.filter((Report.citizen_id == user.id) | (Report.citizen_name == user.name))
        else:
            query = query.filter(Report.citizen_name == username)
    elif role == "driver" and username:
        # Match driver assigned
        user = db.query(User).filter_by(username=username).first()
        if user:
            query = query.filter((Report.driver_id == user.id) | (Report.driver_name == user.name))
        else:
            query = query.filter(Report.driver_name == username)
            
    # Return all for admin or default
    return query.order_by(Report.priority_score.desc()).all()

@router.post("", response_model=ReportResponse)
def create_report(payload: ReportCreate, db: Session = Depends(get_db)) -> Report:
    if not payload.title:
        raise HTTPException(status_code=400, detail="Title is required")
        
    analysis = ai_service.analyze_waste(payload.category, payload.quantity)
    
    # Try to find citizen user
    citizen = db.query(User).filter_by(name=payload.citizen_name).first()
    if not citizen:
        # Fallback to lookup by username
        citizen = db.query(User).filter_by(username=payload.citizen_name).first()
        
    citizen_id = citizen.id if citizen else None
    citizen_name = citizen.name if citizen else payload.citizen_name
    
    new_report = Report(
        title=payload.title,
        category=payload.category,
        quantity=payload.quantity,
        location=payload.location,
        latitude=payload.latitude,
        longitude=payload.longitude,
        citizen_name=citizen_name,
        citizen_id=citizen_id,
        status="submitted",
        priority_score=analysis.get("priority_score", 50),
        ai_window=analysis.get("recommended_window", "08:00-11:00")
    )
    
    db.add(new_report)
    db.commit()
    db.refresh(new_report)
    return new_report

@router.post("/{id}/assign", response_model=ReportResponse)
def assign_report(id: int, payload: ReportAssignDriver, db: Session = Depends(get_db)) -> Report:
    report = db.query(Report).filter_by(id=id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
        
    driver = db.query(User).filter_by(id=payload.driver_id, role="driver").first()
    if not driver:
        raise HTTPException(status_code=404, detail="Driver not found")
        
    report.driver_id = driver.id
    report.driver_name = driver.name
    report.status = "assigned"
    
    db.commit()
    db.refresh(report)
    return report

@router.patch("/{id}/status", response_model=ReportResponse)
def update_report_status(id: int, payload: ReportUpdateStatus, db: Session = Depends(get_db)) -> Report:
    report = db.query(Report).filter_by(id=id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
        
    report.status = payload.status
    if payload.driver_notes is not None:
        report.driver_notes = payload.driver_notes
    if payload.proof_photo_url is not None:
        report.proof_photo_url = payload.proof_photo_url
        
    # If completed/collected, reward points to citizen
    if payload.status == "collected" and report.citizen_id:
        citizen = db.query(User).filter_by(id=report.citizen_id).first()
        if citizen:
            # Reward 10 eco points per kg of waste collected
            citizen.points += (report.quantity * 10)
            
    db.commit()
    db.refresh(report)
    return report

