import httpx

from fastapi import APIRouter,HTTPException
from app.core.config import settings

router = APIRouter(
    prefix="/workflow",
    tags=["Workflow Integration"]
)

@router.post("/test")
def test_n8n_connection():
    if not settings.N8N_WEBHOOK_URL:
        raise HTTPException(
            status_code=500,
            detail="N8N_WEBHOOK_URL is not configured"
        )

    payload = {
        "message":"Hello from FastAPI",
        "project":"Competitive Analysis",
        "event":"connection_test"
    }

    try:
        response = httpx.post(
            settings.N8N_WEBHOOK_URL,
            json=payload,
            timeout=59
        )

        response.raise_for_status()

        return {
            "status":"success",
            "message":"FastAPI connected to n8n",
            "n8n_response":response.json()
                if response.content else None
        }

    except httpx.HTTPError as error:
        raise HTTPException(
            status_code=502,
            detail=f"n8n connection failed: {str(error)}"
        )
