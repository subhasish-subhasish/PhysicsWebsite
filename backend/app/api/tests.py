import json
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import Question, Attempt, AttemptAnswer, User
from app.schemas import TestSubmission
from app.dependencies import current_user

router = APIRouter(prefix="/tests", tags=["Mock tests"])

@router.get("/sample")
def sample_test(db: Session = Depends(get_db)):
    questions = db.query(Question).filter(Question.status == "published").order_by(Question.id).limit(5).all()
    return {"title": "Physics Diagnostic Test", "duration_minutes": 15,
            "instructions": ["Choose one answer for MCQs.", "Submit before the timer ends.",
                             "Unanswered questions receive zero marks."],
            "questions": [{"id": q.id, "chapter": q.chapter, "prompt": q.prompt,
                           "options": json.loads(q.options_json), "type": q.kind,
                           "marks": q.marks, "negative_marks": q.negative_marks} for q in questions]}

@router.post("/submit")
def submit_test(payload: TestSubmission, user: User = Depends(current_user), db: Session = Depends(get_db)):
    if not payload.answers or len(payload.answers) > 200:
        raise HTTPException(status_code=422, detail="Submit between 1 and 200 answers")
    if len({a.question_id for a in payload.answers}) != len(payload.answers):
        raise HTTPException(status_code=422, detail="Duplicate question IDs are not allowed")
    score, max_score, correct, attempted = 0.0, 0.0, 0, 0
    review, answer_rows = [], []
    for item in payload.answers:
        q = db.get(Question, item.question_id)
        if not q or q.status != "published":
            raise HTTPException(status_code=400, detail=f"Unknown or unavailable question id: {item.question_id}")
        answer = item.answer.strip()
        is_correct = answer.casefold() == q.answer.strip().casefold()
        awarded = 0.0
        max_score += q.marks
        if answer:
            attempted += 1
            if is_correct:
                awarded, correct = q.marks, correct + 1
            else:
                awarded = -q.negative_marks
        score += awarded
        answer_rows.append((q, answer, is_correct, awarded))
        review.append({"question_id": q.id, "correct": is_correct, "your_answer": answer,
                       "correct_answer": q.answer, "explanation": q.explanation})
    attempt = Attempt(user_id=user.id, submitted_at=datetime.now(timezone.utc),
                      score=round(score, 2), max_score=round(max_score, 2),
                      accuracy_percent=round(correct / attempted * 100, 1) if attempted else 0,
                      status="submitted")
    db.add(attempt)
    db.flush()
    for q, answer, is_correct, awarded in answer_rows:
        db.add(AttemptAnswer(attempt_id=attempt.id, question_id=q.id, answer=answer,
                             is_correct=is_correct, awarded_marks=awarded))
    db.commit()
    return {"attempt_id": attempt.id, "score": attempt.score, "max_score": attempt.max_score,
            "correct": correct, "attempted": attempted, "total": len(payload.answers),
            "accuracy_percent": attempt.accuracy_percent, "review": review}
