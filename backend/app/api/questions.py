import json
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import Question

router = APIRouter(prefix="/questions", tags=["Question bank"])

@router.get("")
def list_questions(chapter: str | None = None, type: str | None = Query(default=None),
                   difficulty: str | None = None, level: str | None = None,
                   exam: str | None = None, db: Session = Depends(get_db)):
    q = db.query(Question).filter(Question.status == "published")
    if chapter: q = q.filter(Question.chapter == chapter)
    if type: q = q.filter(Question.kind == type)
    if difficulty: q = q.filter(Question.difficulty == difficulty)
    if level: q = q.filter(Question.level == level)
    if exam: q = q.filter(Question.exam == exam)
    return [{"id": x.id, "chapter": x.chapter, "topic": x.topic, "level": x.level,
             "exam": x.exam, "difficulty": x.difficulty, "type": x.kind,
             "prompt": x.prompt, "options": json.loads(x.options_json),
             "marks": x.marks, "negative_marks": x.negative_marks} for x in q.order_by(Question.id).all()]
