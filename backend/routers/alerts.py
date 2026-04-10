from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime
from database import get_db
import models, schemas
from auth import get_current_user, require_role
import os, logging

logger = logging.getLogger("alerts")
router = APIRouter(prefix="/api/alerts", tags=["Alerts"])

# ── Simulated alert senders ──────────────────────────────────────────────────
def send_sms_simulation(to_phone: str, message: str, student_name: str) -> dict:
    """Simulates Twilio SMS. Replace with actual Twilio client for production."""
    logger.info(f"[SMS ALERT] To: {to_phone} | Student: {student_name} | {message}")
    return {"sid": f"SIM_{datetime.utcnow().timestamp()}", "status": "delivered"}

def send_email_simulation(to_email: str, subject: str, body: str, student_name: str) -> dict:
    """Simulates SendGrid email. Replace with sendgrid.SendGridAPIClient for production."""
    logger.info(f"[EMAIL ALERT] To: {to_email} | Subject: {subject} | Student: {student_name}")
    return {"message_id": f"SIM_{datetime.utcnow().timestamp()}", "status": "sent"}

# ── Endpoints ────────────────────────────────────────────────────────────────
@router.post("/sms", response_model=dict)
def send_sms_alert(
    req: schemas.AlertCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_role("admin", "mentor"))
):
    student = db.query(models.Student).filter_by(id=req.student_id).first()
    student_name = student.user.name if student and student.user else "Unknown"
    mentor_phone = os.getenv("TWILIO_TO_PHONE", "+919999999999")

    result = send_sms_simulation(mentor_phone, req.message, student_name)

    alert = models.Alert(student_id=req.student_id, mentor_id=current_user.id,
                          type="sms", message=req.message, status=result["status"])
    db.add(alert); db.commit(); db.refresh(alert)
    return {"id": alert.id, "status": alert.status, "type": "sms",
            "message": req.message, "sent_at": alert.sent_at.isoformat(),
            "note": "⚡ SMS simulated (configure Twilio credentials for production)"}

@router.post("/email", response_model=dict)
def send_email_alert(
    req: schemas.AlertCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_role("admin", "mentor"))
):
    student = db.query(models.Student).filter_by(id=req.student_id).first()
    student_name = student.user.name if student and student.user else "Unknown"
    mentor_email = current_user.email

    subject = f"⚠️ Academic Risk Alert — {student_name}"
    result = send_email_simulation(mentor_email, subject, req.message, student_name)

    alert = models.Alert(student_id=req.student_id, mentor_id=current_user.id,
                          type="email", message=req.message, status=result["status"])
    db.add(alert); db.commit(); db.refresh(alert)
    return {"id": alert.id, "status": alert.status, "type": "email",
            "message": req.message, "sent_at": alert.sent_at.isoformat(),
            "note": "📧 Email simulated (configure SendGrid API key for production)"}

@router.get("/", response_model=list)
def get_alerts(db: Session = Depends(get_db),
               current_user: models.User = Depends(get_current_user)):
    alerts = db.query(models.Alert).order_by(models.Alert.sent_at.desc()).limit(50).all()
    return [{"id": a.id, "student_id": a.student_id, "type": a.type,
             "message": a.message, "status": a.status,
             "sent_at": a.sent_at.isoformat()} for a in alerts]
