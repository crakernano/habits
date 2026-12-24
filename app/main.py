from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.features.actions.router import router as actions_router

app = FastAPI(
    title="Action Tracker API",
    version="1.0.0",
    description="API para seguimiento diario de acciones",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5500","http://127.0.0.1:5500"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH", "PUT", "DELETE"],
    allow_headers=["Content-Type"],
)

app.include_router(actions_router)