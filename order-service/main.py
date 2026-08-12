from fastapi import FastAPI, Depends, HTTPException
import httpx
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session

# 1. Setup SQLite Database connection for Order Service
DATABASE_URL = "sqlite:///./orders.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# 2. Define the Order Database Model
class OrderModel(Base):
    __tablename__ = "orders"
    order_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer)
    product_id = Column(Integer)
    quantity = Column(Integer)
    status = Column(String)

# Create the database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Order Service with Database", version="2.0")

# URLs of our other microservices
USER_SERVICE_URL = "http://127.0.0.1:8001"
PRODUCT_SERVICE_URL = "http://127.0.0.1:8002"

# Dependency to get database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class OrderCreate(BaseModel):
    user_id: int
    product_id: int
    quantity: int

@app.get("/")
def order_home():
    return {"message": "Welcome to the Order Service (Database-backed)!"}

@app.get("/orders")
def get_orders(db: Session = Depends(get_db)):
    orders = db.query(OrderModel).all()
    return {"orders": orders}

@app.post("/orders")
async def create_order(order: OrderCreate, db: Session = Depends(get_db)):
    async with httpx.AsyncClient() as client:
        # 1. Verify User exists
        try:
            user_response = await client.get(f"{USER_SERVICE_URL}/")
        except httpx.RequestError:
            raise HTTPException(status_code=503, detail="User Service is offline, cannot verify user.")

        # 2. Verify Product and stock
        try:
            product_response = await client.get(f"{PRODUCT_SERVICE_URL}/products")
            if product_response.status_code != 200:
                raise HTTPException(status_code=404, detail="Product service error")
            
            products = product_response.json().get("products", [])
            target_product = next((p for p in products if p["id"] == order.product_id), None)
            
            if not target_product:
                raise HTTPException(status_code=404, detail="Product not found")
            
            if target_product["stock"] < order.quantity:
                raise HTTPException(status_code=400, detail="Insufficient stock available")
                
        except httpx.RequestError:
            raise HTTPException(status_code=503, detail="Product Service is offline, cannot verify product.")

    # 3. Save the new order in the database
    db_order = OrderModel(
        user_id=order.user_id,
        product_id=order.product_id,
        quantity=order.quantity,
        status="Created successfully with database persistence!"
    )
    db.add(db_order)
    db.commit()
    db.refresh(db_order)
    
    return db_order