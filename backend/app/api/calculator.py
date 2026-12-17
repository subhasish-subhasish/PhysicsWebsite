from fastapi import APIRouter, HTTPException
from app.schemas import CalculatorRequest
from app.services.calculator import evaluate

router = APIRouter(prefix="/calculator", tags=["Scientific calculator"])

@router.post("/evaluate")
def calculate(payload: CalculatorRequest):
    try:
        return {"expression": payload.expression,
                "result": evaluate(payload.expression, payload.angle_mode)}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
