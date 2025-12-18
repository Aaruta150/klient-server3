from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from passlib.context import CryptContext

# Додаємо truncate=True, щоб bcrypt не видавав помилку на довгі дані/хеші
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto", bcrypt__truncate_error=False)

# URL для підключення до PostgreSQL
SQLALCHEMY_DATABASE_URL = "postgresql://postgres:admin@localhost/my_rest_db"

# Двигун, який забезпечує зв'язок з БД
engine = create_engine(SQLALCHEMY_DATABASE_URL)

# Фабрика сесій для взаємодії з даними
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Базовий клас для створення моделей таблиць
Base = declarative_base()