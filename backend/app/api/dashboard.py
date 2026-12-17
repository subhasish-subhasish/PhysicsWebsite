from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.db import get_db
from app.dependencies import current_user
from app.models import User, Attempt

router = APIRouter(prefix="/dashboard", tags=["Student dashboard"])

@router.get("/summary")
def summary(user: User = Depends(current_user), db: Session = Depends(get_db)):
    attempts = db.query(Attempt).filter(Attempt.user_id == user.id, Attempt.status == "submitted")
    count = attempts.count()
    avg = db.query(func.avg(Attempt.accuracy_percent)).filter(
        Attempt.user_id == user.id, Attempt.status == "submitted").scalar()
    recent = attempts.order_by(Attempt.submitted_at.desc()).limit(10).all()
    return {"student": {"name": user.full_name, "education_level": user.education_level},
            "tests_completed": count, "average_accuracy": round(avg or 0, 1),
            "recent_attempts": [{"id": a.id, "score": a.score, "max_score": a.max_score,
                                 "accuracy_percent": a.accuracy_percent,
                                 "submitted_at": a.submitted_at} for a in recent]}
