
from fastapi import FastAPI

from app.routers import auth, documents
from app.database import Base, engine
from app import models


Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="AI Study Buddy",
    description="An Adaptive AI Tutor",
    version="1.0.0"
)

app.include_router(auth.router)
app.include_router(documents.router)


@app.get("/")
def home():
    return {
        "message": "Welcome to AI Study Buddy",
        "status": "Application is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
