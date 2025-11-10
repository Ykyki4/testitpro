from fastapi import FastAPI
from app.orders import api as orders_api

app = FastAPI()

app.include_router(orders_api.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to the Order Management API"}


@app.get("/ping")
def read_root():
    return "pong"