from pydantic import BaseModel, Field, EmailStr, ConfigDict
from typing import Optional

class RegisterRequest(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=140)
    password: str = Field(min_length=12, max_length=128)
    education_level: str = Field(default="school", max_length=40)

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    role: str
    education_level: str
    is_active: bool
    model_config = ConfigDict(from_attributes=True)

class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserOut

class CalculatorRequest(BaseModel):
    expression: str = Field(min_length=1, max_length=160)
    angle_mode: str = "radians"

class TestAnswer(BaseModel):
    question_id: int
    answer: str = ""

class TestSubmission(BaseModel):
    answers: list[TestAnswer]

class QuestionCreate(BaseModel):
    chapter: str = Field(min_length=1, max_length=80)
    topic: str = Field(default="", max_length=100)
    level: str = Field(default="higher_secondary", max_length=40)
    exam: str = Field(default="", max_length=80)
    difficulty: str = "medium"
    kind: str = "mcq"
    prompt: str = Field(min_length=3)
    options: list[str] = Field(default_factory=list)
    answer: str = Field(min_length=1, max_length=500)
    explanation: str = ""
    marks: float = Field(default=1, ge=0, le=100)
    negative_marks: float = Field(default=0, ge=0, le=100)
    status: str = "draft"
