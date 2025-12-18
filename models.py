from sqlalchemy import Column, Integer, String, Boolean
from database import Base

class Task(Base):
    __tablename__ = "tasks" # Назва таблиці в базі даних

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)       # Заголовок завдання
    description = Column(String) # Детальний опис
    is_done = Column(Boolean, default=False) # Статус виконання

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    role = Column(String, default="USER") # Ролі: USER або ADMIN