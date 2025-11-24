from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import Contact, Source, Lead
from app.schemas import ContactCreate, ContactResponse, ContactWithDetails
from app.distribution import find_or_create_lead, select_operator_by_weights

router = APIRouter(prefix="/contacts", tags=["contacts"])


@router.post("/", response_model=ContactResponse, status_code=201)
def create_contact(contact: ContactCreate, db: Session = Depends(get_db)):
    """
    Регистрация нового обращения от лида.
    
    Логика:
    1. Находит или создает лида по external_id, phone или email
    2. Проверяет существование источника
    3. Выбирает оператора с учетом весов и лимитов
    4. Создает обращение (может быть без оператора, если подходящих нет)
    """
    # Проверяем, что хотя бы один идентификатор лида указан
    if not contact.external_id and not contact.phone and not contact.email:
        raise HTTPException(
            status_code=400,
            detail="At least one of external_id, phone, or email must be provided"
        )
    
    # Проверяем существование источника
    source = db.query(Source).filter(Source.id == contact.source_id).first()
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")
    
    # Находим или создаем лида
    lead = find_or_create_lead(
        db=db,
        external_id=contact.external_id,
        phone=contact.phone,
        email=contact.email,
        name=contact.name
    )
    
    # Выбираем оператора
    operator = select_operator_by_weights(db, contact.source_id)
    
    # Создаем обращение
    db_contact = Contact(
        lead_id=lead.id,
        source_id=contact.source_id,
        operator_id=operator.id if operator else None,
        message=contact.message,
        status="active"
    )
    db.add(db_contact)
    db.commit()
    db.refresh(db_contact)
    
    return db_contact


@router.get("/", response_model=List[ContactWithDetails])
def list_contacts(db: Session = Depends(get_db)):
    """Получение списка всех обращений с деталями"""
    contacts = db.query(Contact).all()
    result = []
    for contact in contacts:
        result.append(ContactWithDetails(
            id=contact.id,
            lead_id=contact.lead_id,
            source_id=contact.source_id,
            operator_id=contact.operator_id,
            status=contact.status,
            message=contact.message,
            created_at=contact.created_at,
            lead=contact.lead,
            source=contact.source,
            operator=contact.operator if contact.operator else None
        ))
    return result


@router.get("/{contact_id}", response_model=ContactWithDetails)
def get_contact(contact_id: int, db: Session = Depends(get_db)):
    """Получение обращения по ID"""
    contact = db.query(Contact).filter(Contact.id == contact_id).first()
    if not contact:
        raise HTTPException(status_code=404, detail="Contact not found")
    
    return ContactWithDetails(
        id=contact.id,
        lead_id=contact.lead_id,
        source_id=contact.source_id,
        operator_id=contact.operator_id,
        status=contact.status,
        message=contact.message,
        created_at=contact.created_at,
        lead=contact.lead,
        source=contact.source,
        operator=contact.operator if contact.operator else None
    )

