from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import Operator
from app.schemas import OperatorCreate, OperatorUpdate, OperatorResponse

router = APIRouter(prefix="/operators", tags=["operators"])


@router.post("/", response_model=OperatorResponse, status_code=201)
def create_operator(operator: OperatorCreate, db: Session = Depends(get_db)):
    """Создание нового оператора"""
    db_operator = Operator(**operator.model_dump())
    db.add(db_operator)
    db.commit()
    db.refresh(db_operator)
    return db_operator


@router.get("/", response_model=List[OperatorResponse])
def list_operators(db: Session = Depends(get_db)):
    """Получение списка всех операторов"""
    return db.query(Operator).all()


@router.get("/{operator_id}", response_model=OperatorResponse)
def get_operator(operator_id: int, db: Session = Depends(get_db)):
    """Получение оператора по ID"""
    operator = db.query(Operator).filter(Operator.id == operator_id).first()
    if not operator:
        raise HTTPException(status_code=404, detail="Operator not found")
    return operator


@router.patch("/{operator_id}", response_model=OperatorResponse)
def update_operator(
    operator_id: int, 
    operator_update: OperatorUpdate, 
    db: Session = Depends(get_db)
):
    """Обновление оператора (активность, лимит нагрузки)"""
    operator = db.query(Operator).filter(Operator.id == operator_id).first()
    if not operator:
        raise HTTPException(status_code=404, detail="Operator not found")
    
    update_data = operator_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(operator, field, value)
    
    db.commit()
    db.refresh(operator)
    return operator


@router.delete("/{operator_id}", status_code=204)
def delete_operator(operator_id: int, db: Session = Depends(get_db)):
    """Удаление оператора"""
    operator = db.query(Operator).filter(Operator.id == operator_id).first()
    if not operator:
        raise HTTPException(status_code=404, detail="Operator not found")
    
    db.delete(operator)
    db.commit()
    return None

