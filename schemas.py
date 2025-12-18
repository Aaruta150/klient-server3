from pydantic import BaseModel
from typing import Optional

# Базова схема: те, що спільне і для створення, і для отримання
class TaskBase(BaseModel):
    title: str
    description: Optional[str] = None

# Схема для створення: копіює базу (використовується при POST)
class TaskCreate(TaskBase):
    pass

# Схема для відповіді: те, що сервер повертає (додається ID та статус)
class Task(TaskBase):
    id: int
    is_done: bool

    class Config:
        from_attributes = True # Дозволяє Pydantic читати дані з моделей SQLAlchemy