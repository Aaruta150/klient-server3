from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
import models, schemas, database
# Додані імпорти
from fastapi import Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi import status, Depends

# Налаштовуємо папку з шаблонами
templates = Jinja2Templates(directory="templates")

# Створюємо таблиці в базі даних 
models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="Мій перший REST API")

# Функція для отримання доступу до бази даних
def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Подія, яка спрацьовує при кожному запуску сервера
@app.on_event("startup")
def create_initial_users():
    # Відкриваємо з'єднання з базою
    db = database.SessionLocal()
    try:
        # Перевіряємо, чи вже існує користувач boss у таблиці
        if not db.query(models.User).filter(models.User.username == "boss").first():
            
            # Хешуємо паролі
            admin_pass = database.pwd_context.hash("admin123")
            user_pass = database.pwd_context.hash("user123")
            
            # Створюємо об'єкти користувачів з різними ролями
            admin_user = models.User(username="boss", hashed_password=admin_pass, role="ADMIN")
            regular_user = models.User(username="student", hashed_password=user_pass, role="USER")
            
            # Додаємо їх у чергу на запис і підтверджуємо (commit)
            db.add(admin_user)
            db.add(regular_user)
            db.commit()
            
            print("База даних успішно наповнена початковими користувачами.")
    finally:
        # Обов'язково закриваємо з'єднання
        db.close()

security = HTTPBasic()

# Функція для перевірки пароля
def verify_password(plain_password, hashed_password):
    return database.pwd_context.verify(plain_password, hashed_password)

# Головна функція автентифікації 
def get_current_user(credentials: HTTPBasicCredentials = Depends(security), db: Session = Depends(get_db)):
    # 1. Шукаємо користувача в базі
    user = db.query(models.User).filter(models.User.username == credentials.username).first()

    # 2. Перевіряємо логін та пароль (хеш)
    if not user or not verify_password(credentials.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неправильний логін або пароль",
            headers={"WWW-Authenticate": "Basic"},
        )
    return user

# Функція-фільтр для перевірки ролі 
def check_admin_role(current_user: models.User = Depends(get_current_user)):
    if current_user.role != "ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="У вас недостатньо прав! Ця дія доступна лише для ADMIN."
        )
    return current_user

# 1. Отримання всіх завдань (GET) - доступно всім авторизованим (USER, ADMIN)
@app.get("/tasks/", response_model=list[schemas.Task])
def read_tasks(db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    tasks = db.query(models.Task).all()
    return tasks

# 2. Створення завдання (POST) - доступно всім авторизованим (USER, ADMIN)
@app.post("/tasks/", response_model=schemas.Task)
def create_task(task: schemas.TaskCreate, db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    db_task = models.Task(title=task.title, description=task.description)
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task

# 3. Оновлення завдання (PUT) - доступно всім авторизованим (USER, ADMIN)
@app.put("/tasks/{task_id}", response_model=schemas.Task)
def update_task(task_id: int, updated_task: schemas.TaskCreate, db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    db_task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if db_task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    db_task.title = updated_task.title
    db_task.description = updated_task.description
    db.commit()
    db.refresh(db_task)
    return db_task

# 4. Видалення завдання (DELETE) - ТІЛЬКИ ДЛЯ ADMIN
@app.delete("/tasks/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db), admin: models.User = Depends(check_admin_role)):
    db_task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if db_task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    db.delete(db_task)
    db.commit()
    return {"message": f"Адміністратор {admin.username} успішно видалив завдання"}

# Новий ендпоінт для відображення HTML-сторінки
@app.get("/", response_class=HTMLResponse)
def read_root(request: Request, db: Session = Depends(get_db)):
    # Беремо всі завдання з бази
    tasks = db.query(models.Task).all()
    # Відправляємо їх у шаблон index.html
    return templates.TemplateResponse("index.html", {"request": request, "tasks": tasks})