from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func
from typing import List, Optional
from database import get_db
import models, schemas
from auth import get_current_user, require_role

router = APIRouter(prefix="/api/students", tags=["Students"])

def _build_summary(s: models.Student) -> dict:
    """Build a student summary dict from ORM object."""
    att_records = s.attendance_records
    att_pct = None
    if att_records:
        total_att = sum(r.attended for r in att_records)
        total_cls = sum(r.total for r in att_records)
        att_pct = round(total_att / total_cls * 100, 1) if total_cls else None

    ia_avgs = []
    for ar in s.assessment_records:
        scores = [x for x in [ar.ia1, ar.ia2, ar.ia3] if x is not None]
        if scores:
            ia_avgs.append(sum(scores) / len(scores))
    ia_avg = round(sum(ia_avgs) / len(ia_avgs), 1) if ia_avgs else None

    latest = max(s.risk_scores, key=lambda r: r.generated_at) if s.risk_scores else None

    return {
        "id": s.id,
        "name": s.user.name if s.user else "",
        "email": s.user.email if s.user else "",
        "department": s.user.department if s.user else "",
        "semester": s.semester,
        "section": s.section,
        "roll_no": s.roll_no,
        "latest_risk_score": latest.score if latest else None,
        "risk_level": latest.risk_level if latest else None,
        "attendance_pct": att_pct,
        "ia_avg": ia_avg
    }

@router.get("/", response_model=List[dict])
def list_students(
    dept: Optional[str] = None,
    risk: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    q = db.query(models.Student).options(
        joinedload(models.Student.user),
        joinedload(models.Student.attendance_records),
        joinedload(models.Student.assessment_records),
        joinedload(models.Student.risk_scores),
    )
    if current_user.role == "mentor":
        q = q.filter(models.Student.mentor_id == current_user.id)
    elif current_user.role == "student":
        q = q.filter(models.Student.user_id == current_user.id)

    students = q.all()
    summaries = [_build_summary(s) for s in students]

    if dept:
        summaries = [s for s in summaries if (s["department"] or "").lower().startswith(dept.lower())]
    if risk:
        summaries = [s for s in summaries if s["risk_level"] == risk]
    if search:
        sl = search.lower()
        summaries = [s for s in summaries if sl in s["name"].lower() or sl in s["roll_no"].lower()]

    return summaries

@router.get("/{student_id}", response_model=dict)
def get_student(student_id: int, db: Session = Depends(get_db),
                current_user: models.User = Depends(get_current_user)):
    s = db.query(models.Student).options(
        joinedload(models.Student.user),
        joinedload(models.Student.attendance_records),
        joinedload(models.Student.assessment_records),
        joinedload(models.Student.risk_scores),
        joinedload(models.Student.interventions),
        joinedload(models.Student.goals),
    ).filter(models.Student.id == student_id).first()

    if not s:
        raise HTTPException(404, "Student not found")

    if current_user.role == "student" and s.user_id != current_user.id:
        raise HTTPException(403, "Access denied")

    summary = _build_summary(s)
    summary["risk_history"] = [
        {"week": r.week, "score": r.score, "risk_level": r.risk_level,
         "shap_sentence": r.shap_sentence, "generated_at": r.generated_at.isoformat()}
        for r in sorted(s.risk_scores, key=lambda x: x.week)
    ]
    summary["goals"] = [
        {"id": g.id, "title": g.title, "progress": g.progress,
         "completed": g.completed, "due_date": g.due_date.isoformat() if g.due_date else None}
        for g in s.goals
    ]
    summary["interventions"] = [
        {"id": iv.id, "action_type": iv.action_type, "notes": iv.notes,
         "status": iv.status, "created_at": iv.created_at.isoformat(),
         "mentor_name": iv.mentor.name if iv.mentor else ""}
        for iv in sorted(s.interventions, key=lambda x: x.created_at, reverse=True)
    ]
    summary["assessments"] = [
        {"subject": ar.subject, "ia1": ar.ia1, "ia2": ar.ia2, "ia3": ar.ia3, "assignment": ar.assignment}
        for ar in s.assessment_records
    ]
    return summary
