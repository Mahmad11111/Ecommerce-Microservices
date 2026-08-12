from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session

# 1. Setup SQLite Database connection
DATABASE_URL = "sqlite:///./products.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# 2. Define the Database Model (Table structure)
class ProductModel(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    price = Column(Float)
    stock = Column(Integer)

# Create the database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Product Service with Database", version="2.0")

# 3. Proper Dependency to get database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Pydantic schema for validation
class ProductCreate(BaseModel):
    name: str
    price: float
    stock: int

# Seed initial data if table is empty
@app.on_event("startup")
def seed_data():
    db = SessionLocal()
    if db.query(ProductModel).count() == 0:
        initial_products = [
            ProductModel(id=1, name="Laptop", price=1200.0, stock=10),
            ProductModel(id=2, name="Mouse", price=25.0, stock=50),
            ProductModel(id=3, name="Keyboard", price=75.0, stock=30)
        ]
        db.add_all(initial_products)
        db.commit()
    db.close()

@app.get("/")
def product_home():
    return {"message": "Welcome to the Product Service (Database-backed)!"}

@app.get("/products")
def get_products(db: Session = Depends(get_db)):
    products = db.query(ProductModel).all()
    return {"products": products}

@app.post("/products")
def create_product(product: ProductCreate, db: Session = Depends(get_db)):
    db_product = ProductModel(name=product.name, price=product.price, stock=product.stock)
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return {"message": "Product created successfully in database!", "product": db_product}