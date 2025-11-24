from fastapi import FastAPI
from app.database import engine, Base
from app.routers import operators, sources, contacts, leads, stats

# Создаем таблицы в БД
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Mini-CRM Lead Distribution",
    description="Система распределения лидов между операторами по источникам",
    version="1.0.0"
)

# Подключаем роутеры
app.include_router(operators.router)
app.include_router(sources.router)
app.include_router(contacts.router)
app.include_router(leads.router)
app.include_router(stats.router)


@app.get("/")
def root():
    """Корневой эндпоинт"""
    return {
        "message": "Mini-CRM Lead Distribution API",
        "docs": "/docs",
        "version": "1.0.0"
    }

