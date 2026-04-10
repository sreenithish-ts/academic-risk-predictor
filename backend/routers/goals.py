from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from datetime import datetime
from database import get_db
import models, schemas
from auth import get_current_user, require_role

router = APIRouter(prefix="/api/goals", tags=["Goals"])

@router.get("/{student_id}", response_model=List[dict])
def get_goals(student_id: int, db: Session = Depends(get_db),
              current_user: models.User = Depends(get_current_user)):
    goals = db.query(models.Goal).filter_by(student_id=student_id).all()
    return [{"id": g.id, "title": g.title, "progress": g.progress,
             "completed": g.completed,
             "due_date": g.due_date.isoformat() if g.due_date else None,
             "created_at": g.created_at.isoformat()} for g in goals]

@router.post("/{student_id}", response_model=dict)
def create_goal(student_id: int, req: schemas.GoalCreate,
                db: Session = Depends(get_db),
                current_user: models.User = Depends(get_current_user)):
    g = models.Goal(student_id=student_id, title=req.title, due_date=req.due_date)
    db.add(g); db.commit(); db.refresh(g)
    return {"id": g.id, "title": g.title, "progress": g.progress, "completed": g.completed}

@router.patch("/{goal_id}", response_model=dict)
def update_goal(goal_id: int, req: schemas.GoalUpdate,
                db: Session = Depends(get_db),
                current_user: models.User = Depends(get_current_user)):
    g = db.query(models.Goal).filter_by(id=goal_id).first()
    if not g:
        raise HTTPException(404, "Goal not found")
    if req.progress is not None:
        g.progress = req.progress
    if req.completed is not None:
        g.completed = req.completed
        if req.completed:
            g.progress = 100
    db.commit()
    return {"id": g.id, "progress": g.progress, "completed": g.completed}

@router.delete("/{goal_id}")
def delete_goal(goal_id: int, db: Session = Depends(get_db),
                current_user: models.User = Depends(get_current_user)):
    g = db.query(models.Goal).filter_by(id=goal_id).first()
    if not g:
        raise HTTPException(404, "Goal not found")
    db.delete(g); db.commit()
    return {"message": "Goal deleted"}
