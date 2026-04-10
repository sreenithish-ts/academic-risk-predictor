from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from typing import List
from datetime import datetime
from database import get_db
import models, schemas
from auth import get_current_user, require_role

router = APIRouter(prefix="/api/interventions", tags=["Interventions"])

@router.post("/", response_model=dict)
def create_intervention(
    req: schemas.InterventionCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_role("mentor","admin"))
):
    iv = models.Intervention(
        mentor_id=current_user.id,
        student_id=req.student_id,
        action_type=req.action_type,
        notes=req.notes,
        follow_up=req.follow_up,
        status="open"
    )
    db.add(iv); db.commit(); db.refresh(iv)
    return {
        "id": iv.id, "student_id": iv.student_id,
        "action_type": iv.action_type, "notes": iv.notes,
        "status": iv.status, "created_at": iv.created_at.isoformat()
    }

@router.get("/", response_model=List[dict])
def list_interventions(db: Session = Depends(get_db),
                       current_user: models.User = Depends(get_current_user)):
    q = db.query(models.Intervention).options(
        joinedload(models.Intervention.mentor),
        joinedload(models.Intervention.student).joinedload(models.Student.user)
    )
    if current_user.role == "mentor":
        q = q.filter(models.Intervention.mentor_id == current_user.id)
    elif current_user.role == "student":
        stu = db.query(models.Student).filter_by(user_id=current_user.id).first()
        if stu:
            q = q.filter(models.Intervention.student_id == stu.id)
    return [
        {"id": iv.id, "student_id": iv.student_id,
         "student_name": iv.student.user.name if iv.student and iv.student.user else "",
         "mentor_id": iv.mentor_id,
         "mentor_name": iv.mentor.name if iv.mentor else "",
         "action_type": iv.action_type, "notes": iv.notes,
         "follow_up": iv.follow_up.isoformat() if iv.follow_up else None,
         "status": iv.status, "created_at": iv.created_at.isoformat()}
        for iv in q.order_by(models.Intervention.created_at.desc()).all()
    ]

@router.get("/{student_id}", response_model=List[dict])
def get_student_interventions(student_id: int, db: Session = Depends(get_db),
                               current_user: models.User = Depends(get_current_user)):
    ivs = db.query(models.Intervention).options(
        joinedload(models.Intervention.mentor)
    ).filter_by(student_id=student_id).order_by(models.Intervention.created_at.desc()).all()
    return [
        {"id": iv.id, "action_type": iv.action_type, "notes": iv.notes,
         "mentor_name": iv.mentor.name if iv.mentor else "",
         "status": iv.status, "created_at": iv.created_at.isoformat()}
        for iv in ivs
    ]

@router.patch("/{iv_id}/resolve", response_model=dict)
def resolve_intervention(iv_id: int, db: Session = Depends(get_db),
                          current_user: models.User = Depends(require_role("mentor","admin"))):
    iv = db.query(models.Intervention).filter_by(id=iv_id).first()
    if not iv:
        raise HTTPException(404, "Intervention not found")
    iv.status = "resolved"
    db.commit()
    return {"id": iv.id, "status": iv.status}
