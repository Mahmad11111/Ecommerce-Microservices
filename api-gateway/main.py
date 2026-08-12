from fastapi import FastAPI, HTTPException
import httpx

app = FastAPI(title="API Gateway", version="1.0")

# URLs of our individual microservices
USER_SERVICE_URL = "http://127.0.0.1:8001"
PRODUCT_SERVICE_URL = "http://127.0.0.1:8002"
ORDER_SERVICE_URL = "http://127.0.0.1:8003"

@app.get("/")
def gateway_home():
    return {"message": "Welcome to the E-Commerce API Gateway!"}

# --- USER SERVICE ROUTES FORWARDING ---
@app.get("/users")
async def get_users_from_gateway():
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f"{USER_SERVICE_URL}/")
            return response.json()
        except httpx.RequestError:
            raise HTTPException(status_code=503, detail="User Service is offline")

# --- PRODUCT SERVICE ROUTES FORWARDING ---
@app.get("/gateway/products")
async def get_products_from_gateway():
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f"{PRODUCT_SERVICE_URL}/products")
            return response.json()
        except httpx.RequestError:
            raise HTTPException(status_code=503, detail="Product Service is offline")

@app.post("/gateway/orders")
async def create_order_through_gateway(order_data: dict):
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(f"{ORDER_SERVICE_URL}/orders", json=order_data)
            return response.json()
        except httpx.RequestError:
            raise HTTPException(status_code=503, detail="Order Service is offline")