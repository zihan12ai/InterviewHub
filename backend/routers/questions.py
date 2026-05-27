from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query

from ..auth import get_current_user, require_admin
from ..db import Database
from ..models import (
    Difficulty,
    QuestionCreate,
    QuestionListResponse,
    QuestionType,
    QuestionUpdate,
    StudyStatus,
)

router = APIRouter(prefix="/api/questions", tags=["questions"])


def get_db() -> Database:
    from ..main import db
    return db


@router.get("", response_model=QuestionListResponse)
async def list_questions(
    keyword: Optional[str] = None,
    status: Optional[StudyStatus] = None,
    type: Optional[QuestionType] = None,
    difficulty: Optional[Difficulty] = None,
    company: Optional[str] = None,
    tag: Optional[str] = None,
    min_frequency: int = Query(0, ge=0),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Database = Depends(get_db),
):
    questions, total = db.list_questions(
        keyword=keyword,
        status=status,
        question_type=type,
        difficulty=difficulty,
        company=company,
        tag=tag,
        min_frequency=min_frequency,
        page=page,
        page_size=page_size,
    )
    return QuestionListResponse(questions=questions, total=total, page=page, page_size=page_size)


@router.get("/stats")
async def get_stats(db: Database = Depends(get_db)):
    return db.get_stats()


@router.get("/{question_id}")
async def get_question(question_id: int, db: Database = Depends(get_db)):
    q = db.get_question(question_id)
    if not q:
        raise HTTPException(status_code=404, detail="题目不存在")
    return q


@router.post("", status_code=201)
async def create_question(
    data: QuestionCreate,
    db: Database = Depends(get_db),
    user: dict = Depends(require_admin),
):
    existing = db.find_similar(data.question)
    if existing:
        raise HTTPException(status_code=409, detail=f"相似题目已存在 (id={existing.id})")
    return db.create_question(data)


@router.put("/{question_id}")
async def update_question(
    question_id: int,
    data: QuestionUpdate,
    db: Database = Depends(get_db),
    user: dict = Depends(require_admin),
):
    updates = data.model_dump(exclude_unset=True)
    if not updates:
        raise HTTPException(status_code=400, detail="没有需要更新的字段")
    result = db.update_question(question_id, updates)
    if not result:
        raise HTTPException(status_code=404, detail="题目不存在")
    return result


@router.delete("/{question_id}")
async def delete_question(
    question_id: int,
    db: Database = Depends(get_db),
    user: dict = Depends(require_admin),
):
    if not db.delete_question(question_id):
        raise HTTPException(status_code=404, detail="题目不存在")
    return {"ok": True}


@router.post("/{question_id}/category/{category_id}")
async def assign_category(
    question_id: int,
    category_id: int,
    db: Database = Depends(get_db),
    user: dict = Depends(require_admin),
):
    db.assign_category(question_id, category_id)
    return {"ok": True}


@router.delete("/{question_id}/category/{category_id}")
async def remove_category(
    question_id: int,
    category_id: int,
    db: Database = Depends(get_db),
    user: dict = Depends(require_admin),
):
    db.remove_category(question_id, category_id)
    return {"ok": True}
