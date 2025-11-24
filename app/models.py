from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Operator(Base):
    """Оператор - сотрудник, который обрабатывает обращения лидов"""
    __tablename__ = "operators"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    is_active = Column(Boolean, default=True, nullable=False)
    max_load = Column(Integer, default=10, nullable=False)  # Лимит активных обращений
    
    # Связь с весами по источникам
    source_weights = relationship("SourceWeight", back_populates="operator", cascade="all, delete-orphan")
    # Связь с обращениями
    contacts = relationship("Contact", back_populates="operator")


class Source(Base):
    """Источник/бот - канал, из которого приходят обращения"""
    __tablename__ = "sources"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, unique=True, index=True)
    description = Column(String, nullable=True)
    
    # Связь с весами операторов
    operator_weights = relationship("SourceWeight", back_populates="source", cascade="all, delete-orphan")
    # Связь с обращениями
    contacts = relationship("Contact", back_populates="source")


class SourceWeight(Base):
    """Вес оператора для конкретного источника (компетенция/доля трафика)"""
    __tablename__ = "source_weights"

    id = Column(Integer, primary_key=True, index=True)
    operator_id = Column(Integer, ForeignKey("operators.id"), nullable=False)
    source_id = Column(Integer, ForeignKey("sources.id"), nullable=False)
    weight = Column(Integer, nullable=False, default=1)  # Вес для распределения
    
    operator = relationship("Operator", back_populates="source_weights")
    source = relationship("Source", back_populates="operator_weights")


class Lead(Base):
    """Лид - конечный клиент, который может обращаться из разных источников"""
    __tablename__ = "leads"

    id = Column(Integer, primary_key=True, index=True)
    external_id = Column(String, unique=True, index=True, nullable=True)  # Внешний ID (телефон, email и т.п.)
    phone = Column(String, index=True, nullable=True)
    email = Column(String, index=True, nullable=True)
    name = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Связь с обращениями
    contacts = relationship("Contact", back_populates="lead", cascade="all, delete-orphan")


class Contact(Base):
    """Обращение/контакт - конкретный факт обращения лида из источника"""
    __tablename__ = "contacts"

    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=False)
    source_id = Column(Integer, ForeignKey("sources.id"), nullable=False)
    operator_id = Column(Integer, ForeignKey("operators.id"), nullable=True)  # Может быть None, если оператор не найден
    status = Column(String, default="active", nullable=False)  # active, closed, etc.
    message = Column(String, nullable=True)  # Дополнительные данные обращения
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    lead = relationship("Lead", back_populates="contacts")
    source = relationship("Source", back_populates="contacts")
    operator = relationship("Operator", back_populates="contacts")

