from fastapi.responses import PlainTextResponse
from app.services.report_formatter import format_report_as_markdown
from fastapi import APIRouter,Depends,HTTPException,status,BackgroundTasks,Header
from sqlalchemy.orm import Session
import secrets

from fastapi.responses import PlainTextResponse
from app.services.report_formatter import format_report_as_markdown
from datetime import datetime, timezone

from app.models.email_connection import EmailConnection
from app.models.email_delivery import EmailDelivery
from app.services.email_service import send_gmail_report
from app.database.connection import get_db
from app.models.user import User
from app.models.report import Report
from app.models.analysis import Analysis
from app.schemas.analysis import AnalysisCreate,AnalysisResponse
from app.services.workflow_service import trigger_analysis_workflow
from app.core.dependencies import get_current_user
from app.core.config import settings
from app.schemas.report import ReportCallback

router = APIRouter(prefix="/analysis",tags=["Competive Analysis"])

@router.post("",status_code=status.HTTP_201_CREATED)
def create_analysis(data:AnalysisCreate,background_task:BackgroundTasks,db:Session=Depends(get_db),current_user:User = Depends(get_current_user)):

    analysis = Analysis(
        user_id=current_user.id,
        company_name = data.company_name,
        company_website = str(data.company_website) if data.company_website else None,
        competitor_one  = data.competitors[0].name,
        competitor_one_website = str(data.competitors[0].website),
        competitor_two  = data.competitors[1].name,
        competitor_two_website = str(data.competitors[1].website),
        priorities = data.priorities,
        recipient_email = str(data.recipient_email),
        status="queued"
    )


    try:
        db.add(analysis)
        db.commit()

        db.refresh(analysis)

        background_task.add_task(
            trigger_analysis_workflow,
            analysis
        )

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code = 500,
            detail = f"Unable to create analysis: {str(e)}"
        )
    return analysis


@router.get("",response_model=list[AnalysisResponse])
def get_analyses(db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    analyses = db.query(Analysis).filter(
        Analysis.user_id == current_user.id
    ).order_by(
        Analysis.created_at.desc()
    ).all()

    return analyses

@router.get("/{analysis_id}",response_model=AnalysisResponse)
def get_analysis(analysis_id:int,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    analysis = db.query(Analysis).filter(
        Analysis.id == analysis_id,
        Analysis.user_id == current_user.id
    ).first()

    if not analysis:
        raise HTTPException(status_code=404,detail="Analysis not found")

    return analysis


@router.get("/{analysis_id}/report")
def get_analysis_report(
    analysis_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Check analysis ownership
    analysis = db.query(Analysis).filter(
        Analysis.id == analysis_id,
        Analysis.user_id == current_user.id
    ).first()

    if not analysis:
        raise HTTPException(
            status_code=404,
            detail="Analysis not found"
        )

    # Fetch saved report
    report = db.query(Report).filter(
        Report.analysis_id == analysis.id
    ).first()

    if not report:
        raise HTTPException(
            status_code=404,
            detail="Report has not been generated yet"
        )

    return {
        "status": "success",
        "analysis_id": analysis.id,
        "report_id": report.id,
        "structured_data": report.structured_data,
        "created_at": report.created_at
    }




@router.get("/{analysis_id}/report/markdown")
def download_analysis_report_markdown(
    analysis_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    analysis = db.query(Analysis).filter(
        Analysis.id == analysis_id,
        Analysis.user_id == current_user.id
    ).first()

    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")

    report = db.query(Report).filter(
        Report.analysis_id == analysis.id
    ).first()

    if not report or not report.structured_data:
        raise HTTPException(status_code=404, detail="Report not found")

    markdown_content = format_report_as_markdown(report.structured_data)

    return PlainTextResponse(
        content=markdown_content,
        media_type="text/markdown",
        headers={
            "Content-Disposition": f'attachment; filename="analysis_{analysis_id}_report.md"'
        }
    )

@router.post("/callback/report")
def save_analysis_report(data:ReportCallback,x_n8n_secret:str = Header(...,alias="X-N8N-SECRET"),db:Session=Depends(get_db)):
    if not secrets.compare_digest(
        x_n8n_secret,
        settings.N8N_CALLBACK_SECRET
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid callback secret"
        )

    if data.report_status != "validated":
        raise HTTPException(
            status_code=400,
            detail="Report is not validated"
        )

    analysis = db.query(Analysis).filter(
        Analysis.id == data.analysis_id,
        Analysis.user_id == data.user_id
    ).first()

    if not analysis:
        raise HTTPException(
            status_code=404,
            detail="Analysis not found"
        )

    try:
        report = db.query(Report).filter(
            Report.analysis_id == analysis.id
        ).first()

        if report:
            report.structured_data = data.report

        else:
            report = Report(
                analysis_id=analysis.id,
                structured_data=data.report
            )
            db.add(report)


        analysis.status = "completed"
        analysis.error_message = None

        db.commit()
        db.refresh(report)

        return {
            "status":"success",
            "message":"Report Save successfully",
            "analysis_id":analysis.id,
            "report_id":report.id
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Unable to save report : {str(e)}"
        )





@router.post("/{analysis_id}/send-email")
def send_analysis_email(
    analysis_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # 1. Verify analysis ownership
    analysis = db.query(Analysis).filter(
        Analysis.id == analysis_id,
        Analysis.user_id == current_user.id
    ).first()

    if not analysis:
        raise HTTPException(
            status_code=404,
            detail="Analysis not found"
        )

    # 2. Verify report exists
    report = db.query(Report).filter(
        Report.analysis_id == analysis.id
    ).first()

    if not report or not report.structured_data:
        raise HTTPException(
            status_code=404,
            detail="Report not found"
        )

    # 3. Verify recipient email exists
    if not analysis.recipient_email:
        raise HTTPException(
            status_code=400,
            detail="Recipient email not configured"
        )

    # 4. Get Gmail connection belonging to this user
    connection = db.query(EmailConnection).filter(
        EmailConnection.user_id == current_user.id,
        EmailConnection.provider == "google",
        EmailConnection.is_active == True
    ).order_by(
        EmailConnection.created_at.desc()
    ).first()

    if not connection:
        raise HTTPException(
            status_code=400,
            detail="Please connect your Gmail account first"
        )

    # 5. Create email delivery tracking record
    delivery = EmailDelivery(
        analysis_id=analysis.id,
        user_id=current_user.id,
        connection_id=connection.id,
        recipient_email=analysis.recipient_email,
        status="queued"
    )

    db.add(delivery)
    db.commit()
    db.refresh(delivery)

    # 6. Send email
    try:
        delivery.status = "sending"
        db.commit()

        result = send_gmail_report(
            connection=connection,
            recipient_email=analysis.recipient_email,
            report_data=report.structured_data
        )

        delivery.status = "sent"
        delivery.sent_at = datetime.now(timezone.utc)
        delivery.error_message = None

        db.commit()

        return {
            "status": "success",
            "message": "Competitive analysis report emailed successfully",
            "analysis_id": analysis.id,
            "delivery_id": delivery.id,
            "sender": connection.email_address,
            "recipient": analysis.recipient_email,
            "email_message_id": result["message_id"]
        }

    except Exception:
        db.rollback()

        failed_delivery = db.query(EmailDelivery).filter(
            EmailDelivery.id == delivery.id,
            EmailDelivery.user_id == current_user.id
        ).first()

        if failed_delivery:
            failed_delivery.status = "failed"
            failed_delivery.error_message = "Email delivery failed. Check server logs."
            db.commit()

        raise HTTPException(
            status_code=500,
            detail="Unable to send report email. Check server logs."
        )
