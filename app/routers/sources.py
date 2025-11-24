from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import Source, SourceWeight, Operator
from app.schemas import (
    SourceCreate, 
    SourceResponse, 
    SourceDistributionUpdate,
    SourceDistributionConfig
)

router = APIRouter(prefix="/sources", tags=["sources"])


@router.post("/", response_model=SourceResponse, status_code=201)
def create_source(source: SourceCreate, db: Session = Depends(get_db)):
    """Создание нового источника (бота)"""
    db_source = Source(**source.model_dump())
    db.add(db_source)
    db.commit()
    db.refresh(db_source)
    return db_source


@router.get("/", response_model=List[SourceResponse])
def list_sources(db: Session = Depends(get_db)):
    """Получение списка всех источников"""
    return db.query(Source).all()


@router.get("/{source_id}", response_model=SourceResponse)
def get_source(source_id: int, db: Session = Depends(get_db)):
    """Получение источника по ID"""
    source = db.query(Source).filter(Source.id == source_id).first()
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")
    return source


@router.post("/{source_id}/distribution", response_model=SourceResponse)
def set_source_distribution(
    source_id: int,
    distribution: SourceDistributionUpdate,
    db: Session = Depends(get_db)
):
    """
    Настройка распределения операторов для источника.
    Удаляет старые настройки и создает новые.
    """
    source = db.query(Source).filter(Source.id == source_id).first()
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")
    
    # Удаляем старые веса
    db.query(SourceWeight).filter(SourceWeight.source_id == source_id).delete()
    
    # Создаем новые веса
    for config in distribution.operators:
        # Проверяем, что оператор существует
        operator = db.query(Operator).filter(Operator.id == config.operator_id).first()
        if not operator:
            raise HTTPException(
                status_code=404, 
                detail=f"Operator {config.operator_id} not found"
            )
        
        source_weight = SourceWeight(
            source_id=source_id,
            operator_id=config.operator_id,
            weight=config.weight
        )
        db.add(source_weight)
    
    db.commit()
    db.refresh(source)
    return source


@router.get("/{source_id}/distribution")
def get_source_distribution(source_id: int, db: Session = Depends(get_db)):
    """Получение текущей конфигурации распределения для источника"""
    source = db.query(Source).filter(Source.id == source_id).first()
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")
    
    weights = db.query(SourceWeight).filter(SourceWeight.source_id == source_id).all()
    
    return {
        "source_id": source_id,
        "source_name": source.name,
        "operators": [
            {
                "operator_id": w.operator_id,
                "operator_name": w.operator.name,
                "weight": w.weight
            }
            for w in weights
        ]
    }

