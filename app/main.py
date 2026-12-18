from app.routers import auth, analysis, workflow, email
from fastapi import FastAPI, HTTPException

from app.core.config import settings
from app.database.connection import check_database,engine,Base

from app import models
from app.routers import auth,analysis,workflow


app = FastAPI(
    title=settings.APP_NAME,
    description="AI Powered Competitive Analysis System",
    version="1.0.0"
)

app.include_router(auth.router)
app.include_router(analysis.router)
app.include_router(workflow.router)
app.include_router(email.router)

@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)


@app.get("/")
def home():

    return {
        "message": "Competitive Analysis API is running"
    }


@app.get("/health")
def health_check():
    try:
        check_database()
        return {
            "status": "healthy",
            "database": "connected"
        }

    except Exception:
        raise HTTPException(
            status_code=503,
            detail={
                "status": "unhealthy",
                "database": "disconnected"
            }
        )
