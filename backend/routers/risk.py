from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from typing import List
from database import get_db
import models, schemas, json
from auth import get_current_user
from ml.predict import predict, explain

router = APIRouter(prefix="/api/risk", tags=["Risk"])

@router.post("/predict", response_model=dict)
def run_prediction(req: schemas.PredictRequest, db: Session = Depends(get_db),
                   current_user: models.User = Depends(get_current_user)):
    s = db.query(models.Student).filter(models.Student.id == req.student_id).first()
    if not s:
        raise HTTPException(404, "Student not found")

    ia3 = req.ia3 or req.ia2
    ia_trend = (req.ia2 - req.ia1)
    att_trend = 0.0
    sub_trend = req.submission_trend or 0.0

    score, label = predict(req.attendance_pct, req.ia1, req.ia2, ia3,
                            req.assignment_rate, ia_trend, att_trend, sub_trend)
    factors, sentence = explain(req.attendance_pct, req.ia1, req.ia2, ia3,
                                 req.assignment_rate, ia_trend, att_trend, sub_trend)

    level = "high" if score >= 70 else ("medium" if score >= 40 else "low")

    # Determine the next week number
    existing = db.query(models.RiskScore).filter_by(student_id=s.id).all()
    week = (max((r.week for r in existing), default=0) + 1)

    rs = models.RiskScore(
        student_id=s.id, score=round(score, 1), risk_level=level,
        shap_json=json.dumps(factors), shap_sentence=sentence, week=week
    )
    db.add(rs); db.commit(); db.refresh(rs)

    return {
        "student_id": req.student_id,
        "risk_score": round(score, 1),
        "risk_level": level,
        "shap_factors": factors,
        "shap_sentence": sentence,
        "week": week
    }

@router.get("/scores/{student_id}", response_model=List[dict])
def get_risk_history(student_id: int, db: Session = Depends(get_db),
                     current_user: models.User = Depends(get_current_user)):
    scores = db.query(models.RiskScore).filter_by(
        student_id=student_id
    ).order_by(models.RiskScore.week).all()
    return [
        {"week": r.week, "score": r.score, "risk_level": r.risk_level,
         "shap_factors": json.loads(r.shap_json) if r.shap_json else [],
         "shap_sentence": r.shap_sentence,
         "generated_at": r.generated_at.isoformat()}
        for r in scores
    ]

@router.get("/all", response_model=List[dict])
def get_all_risk_scores(db: Session = Depends(get_db),
                        current_user: models.User = Depends(get_current_user)):
    """Latest risk score per student — for admin/mentor overview."""
    from sqlalchemy import func, and_
    subq = (db.query(models.RiskScore.student_id,
                     func.max(models.RiskScore.generated_at).label("latest"))
            .group_by(models.RiskScore.student_id).subquery())

    rows = (db.query(models.RiskScore)
            .join(subq, and_(models.RiskScore.student_id == subq.c.student_id,
                              models.RiskScore.generated_at == subq.c.latest))
            .all())
    return [
        {"student_id": r.student_id, "score": r.score,
         "risk_level": r.risk_level, "shap_sentence": r.shap_sentence,
         "generated_at": r.generated_at.isoformat()}
        for r in rows
    ]
