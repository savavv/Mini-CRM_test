from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime


# Оператор
class OperatorBase(BaseModel):
    name: str
    is_active: bool = True
    max_load: int = 10


class OperatorCreate(OperatorBase):
    pass


class OperatorUpdate(BaseModel):
    name: Optional[str] = None
    is_active: Optional[bool] = None
    max_load: Optional[int] = None


class OperatorResponse(OperatorBase):
    id: int
    
    class Config:
        from_attributes = True


# Источник
class SourceBase(BaseModel):
    name: str
    description: Optional[str] = None


class SourceCreate(SourceBase):
    pass


class SourceResponse(SourceBase):
    id: int
    
    class Config:
        from_attributes = True


# Вес оператора для источника
class SourceWeightBase(BaseModel):
    operator_id: int
    weight: int = 1


class SourceWeightCreate(SourceWeightBase):
    pass


class SourceWeightResponse(SourceWeightBase):
    id: int
    source_id: int
    
    class Config:
        from_attributes = True


# Настройка распределения для источника
class SourceDistributionConfig(BaseModel):
    operator_id: int
    weight: int


class SourceDistributionUpdate(BaseModel):
    operators: List[SourceDistributionConfig]


# Лид
class LeadBase(BaseModel):
    external_id: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    name: Optional[str] = None


class LeadCreate(LeadBase):
    pass


class LeadResponse(LeadBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# Обращение
class ContactBase(BaseModel):
    source_id: int
    message: Optional[str] = None


class ContactCreate(ContactBase):
    # Данные для идентификации лида (хотя бы одно должно быть указано)
    external_id: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    name: Optional[str] = None


class ContactResponse(BaseModel):
    id: int
    lead_id: int
    source_id: int
    operator_id: Optional[int] = None
    status: str
    message: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class ContactWithDetails(ContactResponse):
    lead: LeadResponse
    source: SourceResponse
    operator: Optional[OperatorResponse] = None


# Статистика
class OperatorStats(BaseModel):
    operator: OperatorResponse
    active_contacts_count: int
    total_contacts_count: int


class SourceStats(BaseModel):
    source: SourceResponse
    total_contacts_count: int
    contacts_by_operator: List[OperatorStats]

