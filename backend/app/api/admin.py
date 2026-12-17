import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.db import get_db
from app.dependencies import require_admin
from app.models import User, Question, Test, Attempt, AuditLog
from app.schemas import QuestionCreate
from app.models import utcnow

router = APIRouter(prefix="/admin", tags=["Administration"])

@router.get("/overview")
def overview(_: User = Depends(require_admin), db: Session = Depends(get_db)):
    return {
        "users": db.query(func.count(User.id)).scalar() or 0,
        "active_users": db.query(func.count(User.id)).filter(User.is_active == True).scalar() or 0,
        "questions": db.query(func.count(Question.id)).scalar() or 0,
        "published_questions": db.query(func.count(Question.id)).filter(Question.status == "published").scalar() or 0,
        "tests": db.query(func.count(Test.id)).scalar() or 0,
        "attempts": db.query(func.count(Attempt.id)).scalar() or 0
    }

@router.get("/users")
def users(_: User = Depends(require_admin), db: Session = Depends(get_db), limit: int = 100):
    limit = max(1, min(limit, 250))
    return [{"id": u.id, "email": u.email, "full_name": u.full_name, "role": u.role,
             "is_active": u.is_active, "created_at": u.created_at}
            for u in db.query(User).order_by(User.created_at.desc()).limit(limit).all()]

@router.post("/questions", status_code=201)
def create_question(payload: QuestionCreate, actor: User = Depends(require_admin),
                    db: Session = Depends(get_db)):
    if payload.kind not in ("mcq", "numerical", "short", "descriptive"):
        raise HTTPException(status_code=422, detail="Unsupported question type")
    if payload.status not in ("draft", "published", "archived"):
        raise HTTPException(status_code=422, detail="Unsupported publication status")
    if payload.kind == "mcq" and (len(payload.options) < 2 or payload.answer not in payload.options):
        raise HTTPException(status_code=422, detail="MCQ needs at least two options and an answer from those options")
    q = Question(chapter=payload.chapter, topic=payload.topic, level=payload.level,
                 exam=payload.exam, difficulty=payload.difficulty, kind=payload.kind,
                 prompt=payload.prompt, options_json=json.dumps(payload.options),
                 answer=payload.answer, explanation=payload.explanation, marks=payload.marks,
                 negative_marks=payload.negative_marks, status=payload.status, created_by=actor.id)
    db.add(q)
    db.flush()
    db.add(AuditLog(actor_user_id=actor.id, action="question.created", resource_type="question",
                    resource_id=str(q.id), detail_json={"status": q.status, "level": q.level}))
    db.commit()
    db.refresh(q)
    return {"id": q.id, "status": q.status, "chapter": q.chapter, "level": q.level}

@router.patch("/questions/{question_id}/status")
def update_question_status(question_id: int, payload: dict, actor: User = Depends(require_admin),
                           db: Session = Depends(get_db)):
    q = db.get(Question, question_id)
    if not q:
        raise HTTPException(status_code=404, detail="Question not found")
    new_status = payload.get("status")
    if new_status not in ("draft", "published", "archived"):
        raise HTTPException(status_code=422, detail="Status must be draft, published or archived")
    old_status = q.status
    q.status = new_status
    db.add(AuditLog(actor_user_id=actor.id, action="question.status_changed",
                    resource_type="question", resource_id=str(q.id),
                    detail_json={"from": old_status, "to": new_status}))
    db.commit()
    return {"id": q.id, "status": q.status}

@router.get("/audit")
def audit(_: User = Depends(require_admin), db: Session = Depends(get_db), limit: int = 100):
    rows = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(max(1, min(limit, 250))).all()
    return [{"id": r.id, "actor_user_id": r.actor_user_id, "action": r.action,
             "resource_type": r.resource_type, "resource_id": r.resource_id,
             "detail": r.detail_json, "created_at": r.created_at} for r in rows]
