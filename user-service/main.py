from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session

# 1. Setup SQLite Database connection for User Service
DATABASE_URL = "sqlite:///./users.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# 2. Define the User Database Model
class UserModel(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    email = Column(String, unique=True, index=True)

# Create the database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="User Service with Database", version="2.0")

# Dependency to get database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Pydantic schema for input validation
class UserCreate(BaseModel):
    name: str
    email: str

# Seed initial default user on startup if table is empty
@app.on_event("startup")
def seed_users():
    db = SessionLocal()
    if db.query(UserModel).count() == 0:
        initial_users = [
            UserModel(id=1, name="Munib Ahmad", email="munib@example.com")
        ]
        db.add_all(initial_users)
        db.commit()
    db.close()

@app.get("/")
def user_home(db: Session = Depends(get_db)):
    users = db.query(UserModel).all()
    return {"message": "Welcome to the User Service (Database-backed)!", "users": users}

@app.post("/users")
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    db_user = UserModel(name=user.name, email=user.email)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return {"message": "User created successfully in database!", "user": db_user}