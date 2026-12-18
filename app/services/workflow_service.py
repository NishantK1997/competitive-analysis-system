import httpx

from app.core.config import settings

def trigger_analysis_workflow(analysis):
    if not settings.N8N_WEBHOOK_URL:
        raise ValueError("N8N_WEBHOOK_URL is not configured")

    payload = {
        "event" : "competitive_analysis",
        "analysis_id": analysis.id,
        "user_id":analysis.user_id,
        "company":{
            "name":analysis.company_name,
            "website":analysis.company_website
        },
        "competitors":[
            {
                "name" : analysis.competitor_one,
                "website":analysis.competitor_one_website
            },
            {
                "name":analysis.competitor_two,
                "website":analysis.competitor_two_website
            }
        ],
        "priorities":analysis.priorities or [],
        "recipient_email":analysis.recipient_email
    }

    response = httpx.post(
        settings.N8N_WEBHOOK_URL,
        json=payload,
        timeout=15
    )

    response.raise_for_status()

    return response.json() if response.content else ()
