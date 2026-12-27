from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
#from starlette.routing import Router

from app.features.actions.router import router as actions_router

app = FastAPI(
    title="Action Tracker API",
    version="1.0.0",
    description="API para seguimiento diario de acciones",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5500","http://127.0.0.1:5500","http://192.168.1.29:4568"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH", "PUT", "DELETE"],
    allow_headers=["Content-Type"],
)

app.include_router(actions_router)

# Ficheros estaticos
#static_router = Router()
#static_router.mount("/app/static", StaticFiles(directory="/app/static"), name="static")
web_dir = Path(__file__).resolve().parent / "web"
app.mount("/", StaticFiles(directory=str(web_dir), html=True), name="static")
