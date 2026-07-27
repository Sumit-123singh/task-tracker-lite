from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app import models  # noqa: F401 - ensures models are registered on Base
from app.database import Base, engine
from app.routes import auth_routes, category_routes, task_routes, admin_routes, web_routes

app = FastAPI(
    title="Task Tracker Lite",
    description="User auth, roles, categories and task management API",
    version="1.0.0",
)

Base.metadata.create_all(bind=engine)

app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.include_router(auth_routes.router)
app.include_router(category_routes.router)
app.include_router(task_routes.router)
app.include_router(admin_routes.router)
app.include_router(web_routes.router)


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok"}
