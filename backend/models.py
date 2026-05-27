from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


# ── Enums ───────────────────────────────────────────────────────────────

class QuestionType(str, Enum):
    THEORY = "theory"
    CODING = "coding"
    SYSTEM_DESIGN = "system_design"
    BEHAVIORAL = "behavioral"
    PROJECT = "project"
    EXPERIENCE = "experience"


class Difficulty(int, Enum):
    EASY = 1
    MEDIUM = 2
    HARD = 3


class StudyStatus(str, Enum):
    NEW = "new"
    REVIEWING = "reviewing"
    MASTERED = "mastered"


# ── Question ────────────────────────────────────────────────────────────

class QuestionBase(BaseModel):
    question: str
    type: QuestionType = QuestionType.THEORY
    difficulty: Difficulty = Difficulty.MEDIUM
    company: Optional[str] = None
    role: Optional[str] = None
    tags: list[str] = Field(default_factory=list)


class QuestionCreate(QuestionBase):
    answer: Optional[str] = None
    source_text: Optional[str] = None


class QuestionUpdate(BaseModel):
    question: Optional[str] = None
    answer: Optional[str] = None
    type: Optional[QuestionType] = None
    difficulty: Optional[Difficulty] = None
    company: Optional[str] = None
    role: Optional[str] = None
    tags: Optional[list[str]] = None
    status: Optional[StudyStatus] = None


class Question(QuestionBase):
    id: int
    answer: Optional[str] = None
    frequency: int = 1
    status: StudyStatus = StudyStatus.NEW
    source_text: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class QuestionListResponse(BaseModel):
    questions: list[Question]
    total: int
    page: int
    page_size: int


# ── Tag / Category ──────────────────────────────────────────────────────

class TagCreate(BaseModel):
    name: str


class Tag(BaseModel):
    id: int
    name: str
    question_count: int = 0


class CategoryCreate(BaseModel):
    name: str
    parent_id: Optional[int] = None


class CategoryUpdate(BaseModel):
    name: Optional[str] = None
    parent_id: Optional[int] = None


class Category(BaseModel):
    id: int
    name: str
    parent_id: Optional[int] = None
    children: list[Category] = Field(default_factory=list)
    question_count: int = 0


# ── Extract ─────────────────────────────────────────────────────────────

class ExtractRequest(BaseModel):
    text: str
    company: Optional[str] = None
    role: Optional[str] = None


class ExtractResponse(BaseModel):
    questions_found: int
    questions_new: int
    questions_updated: int
    questions: list[Question]


# ── Auth ────────────────────────────────────────────────────────────────

class LoginRequest(BaseModel):
    password: str


class LoginResponse(BaseModel):
    token: str
    is_admin: bool


class UserInfo(BaseModel):
    is_admin: bool


# ── Stats ───────────────────────────────────────────────────────────────

class Stats(BaseModel):
    total_questions: int
    by_status: dict[str, int]
    by_type: dict[str, int]
    by_difficulty: dict[str, int]
    top_companies: list[dict]
    top_tags: list[dict]
    high_frequency: list[Question]


# ── AI Chat ─────────────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    message: str
    action: Optional[str] = None  # analyze | explain | optimize | followup | practice
    history: list[dict] = Field(default_factory=list)


class ChatResponse(BaseModel):
    reply: str
