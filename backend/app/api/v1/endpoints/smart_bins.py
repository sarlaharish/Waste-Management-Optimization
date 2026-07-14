from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db, SmartBin, Report, User
from app.schemas import SmartBinResponse, SmartBinReport, ReportResponse
from app.services.ai_service import AIService
from app.services.route_service import RouteService
from datetime import datetime

router = APIRouter()
ai_service = AIService()
route_service = RouteService()

@router.get("", response_model=list[SmartBinResponse])
def list_smart_bins(db: Session = Depends(get_db)) -> list[SmartBin]:
    return db.query(SmartBin).all()

@router.post("/{bin_id}/report", response_model=dict[str, object])
def report_smart_bin(
    bin_id: int, 
    payload: SmartBinReport, 
    db: Session = Depends(get_db)
) -> dict[str, object]:
    smart_bin = db.query(SmartBin).filter_by(id=bin_id).first()
    if not smart_bin:
        raise HTTPException(status_code=404, detail="Smart bin not found")
    
    # Update the smart bin status to overflowing
    smart_bin.fill_level = 100
    smart_bin.status = "overflowing"
    smart_bin.last_ping = datetime.utcnow()
    
    # Auto-create a high-priority waste report
    citizen = db.query(User).filter_by(username="john").first() # Assign report default to john or simulate user
    citizen_id = citizen.id if citizen else None
    
    # AI service analyzes
    analysis = ai_service.analyze_waste(smart_bin.category, 10)  # assume 10kg
    
    new_report = Report(
        title=f"Sensor Alert: {smart_bin.name} is full",
        category=smart_bin.category,
        quantity=10,
        location=smart_bin.location,
        latitude=smart_bin.latitude,
        longitude=smart_bin.longitude,
        citizen_name=payload.citizen_name,
        citizen_id=citizen_id,
        status="submitted",
        priority_score=95,  # Auto-fill sensor alerts as high priority
        ai_window=analysis["recommended_window"],
    )
    db.add(new_report)
    db.commit()
    db.refresh(new_report)
    
    return {
        "id": new_report.id,
        "status": new_report.status,
        "message": f"Report generated and dispatched for smart bin {smart_bin.name}!",
        "report": new_report
    }
