import random
from typing import List, Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models import Operator, Source, SourceWeight, Contact


def get_active_contacts_count(db: Session, operator_id: int) -> int:
    """Подсчитывает количество активных обращений у оператора"""
    return db.query(Contact).filter(
        Contact.operator_id == operator_id,
        Contact.status == "active"
    ).count()


def get_available_operators_for_source(
    db: Session, 
    source_id: int
) -> List[Tuple[Operator, int]]:
    """
    Возвращает список доступных операторов для источника с их весами.
    Оператор доступен, если:
    1. Он активен
    2. Его текущая нагрузка (активные обращения) не превышает лимит
    
    Returns: List[(Operator, weight)]
    """
    # Получаем всех операторов с весами для данного источника
    query = db.query(Operator, SourceWeight.weight).join(
        SourceWeight, Operator.id == SourceWeight.operator_id
    ).filter(
        SourceWeight.source_id == source_id,
        Operator.is_active == True
    )
    
    available_operators = []
    for operator, weight in query.all():
        active_count = get_active_contacts_count(db, operator.id)
        if active_count < operator.max_load:
            available_operators.append((operator, weight))
    
    return available_operators


def select_operator_by_weights(
    db: Session,
    source_id: int
) -> Optional[Operator]:
    """
    Выбирает оператора для источника с учетом весов.
    Использует вероятностный выбор: вероятность = вес / сумма_весов
    
    Returns: Operator или None, если подходящих операторов нет
    """
    available = get_available_operators_for_source(db, source_id)
    
    if not available:
        return None
    
    # Если только один оператор - возвращаем его
    if len(available) == 1:
        return available[0][0]
    
    # Вычисляем суммарный вес
    total_weight = sum(weight for _, weight in available)
    
    # Случайный выбор с учетом весов
    random_value = random.uniform(0, total_weight)
    cumulative = 0
    
    for operator, weight in available:
        cumulative += weight
        if random_value <= cumulative:
            return operator
    
    # На всякий случай возвращаем последнего (не должно произойти)
    return available[-1][0]


def find_or_create_lead(
    db: Session,
    external_id: Optional[str] = None,
    phone: Optional[str] = None,
    email: Optional[str] = None,
    name: Optional[str] = None
):
    """
    Находит существующего лида или создает нового.
    Поиск выполняется по external_id, phone или email (в приоритете).
    """
    from app.models import Lead
    
    # Поиск по external_id (если указан)
    if external_id:
        lead = db.query(Lead).filter(Lead.external_id == external_id).first()
        if lead:
            return lead
    
    # Поиск по телефону (если указан)
    if phone:
        lead = db.query(Lead).filter(Lead.phone == phone).first()
        if lead:
            # Обновляем external_id, если он был указан, но лид найден по телефону
            if external_id and not lead.external_id:
                lead.external_id = external_id
            return lead
    
    # Поиск по email (если указан)
    if email:
        lead = db.query(Lead).filter(Lead.email == email).first()
        if lead:
            # Обновляем external_id и phone, если они были указаны
            if external_id and not lead.external_id:
                lead.external_id = external_id
            if phone and not lead.phone:
                lead.phone = phone
            return lead
    
    # Лид не найден - создаем нового
    new_lead = Lead(
        external_id=external_id,
        phone=phone,
        email=email,
        name=name
    )
    db.add(new_lead)
    db.commit()
    db.refresh(new_lead)
    return new_lead

