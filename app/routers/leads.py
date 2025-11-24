from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import Lead, Contact
from app.schemas import LeadResponse, ContactResponse

router = APIRouter(prefix="/leads", tags=["leads"])


@router.get("/", response_model=List[LeadResponse])
def list_leads(db: Session = Depends(get_db)):
    """Получение списка всех лидов"""
    return db.query(Lead).all()


@router.get("/{lead_id}", response_model=LeadResponse)
def get_lead(lead_id: int, db: Session = Depends(get_db)):
    """Получение лида по ID"""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return lead


@router.get("/{lead_id}/contacts", response_model=List[ContactResponse])
def get_lead_contacts(lead_id: int, db: Session = Depends(get_db)):
    """Получение всех обращений конкретного лида"""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    return db.query(Contact).filter(Contact.lead_id == lead_id).all()

