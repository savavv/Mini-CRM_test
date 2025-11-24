from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, case
from typing import List
from app.database import get_db
from app.models import Operator, Source, Contact
from app.schemas import OperatorStats, SourceStats, OperatorResponse, SourceResponse
from app.distribution import get_active_contacts_count

router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("/operators", response_model=List[OperatorStats])
def get_operators_stats(db: Session = Depends(get_db)):
    """Статистика по операторам: количество активных и общих обращений"""
    operators = db.query(Operator).all()
    result = []
    
    for operator in operators:
        active_count = get_active_contacts_count(db, operator.id)
        total_count = db.query(Contact).filter(Contact.operator_id == operator.id).count()
        
        result.append(OperatorStats(
            operator=operator,
            active_contacts_count=active_count,
            total_contacts_count=total_count
        ))
    
    return result


@router.get("/sources", response_model=List[SourceStats])
def get_sources_stats(db: Session = Depends(get_db)):
    """Статистика по источникам: распределение обращений по операторам"""
    sources = db.query(Source).all()
    result = []
    
    for source in sources:
        # Получаем статистику по операторам для этого источника
        operator_stats_query = db.query(
            Operator,
            func.count(Contact.id).label('total_count'),
            func.sum(case((Contact.status == 'active', 1), else_=0)).label('active_count')
        ).join(
            Contact, Operator.id == Contact.operator_id
        ).filter(
            Contact.source_id == source.id
        ).group_by(Operator.id)
        
        contacts_by_operator = []
        for operator, total_count, active_count in operator_stats_query.all():
            contacts_by_operator.append(OperatorStats(
                operator=operator,
                active_contacts_count=int(active_count or 0),
                total_contacts_count=int(total_count or 0)
            ))
        
        total_contacts = db.query(Contact).filter(Contact.source_id == source.id).count()
        
        result.append(SourceStats(
            source=source,
            total_contacts_count=total_contacts,
            contacts_by_operator=contacts_by_operator
        ))
    
    return result

