from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from ..auth import require_admin
from ..db import Database
from ..llm import extract_questions, generate_answer
from ..models import ExtractRequest, ExtractResponse, QuestionCreate, QuestionType, Difficulty

router = APIRouter(prefix="/api/extract", tags=["extract"])


def get_db() -> Database:
    from ..main import db
    return db


@router.post("", response_model=ExtractResponse)
async def extract_from_text(
    req: ExtractRequest,
    db: Database = Depends(get_db),
    user: dict = Depends(require_admin),
):
    raw_questions = await extract_questions(req.text, req.company, req.role)
    if not raw_questions:
        return ExtractResponse(questions_found=0, questions_new=0, questions_updated=0, questions=[])

    new_count = 0
    update_count = 0
    result_questions = []

    for raw in raw_questions[:50]:  # cap at 50
        question_text = raw.get("question", "").strip()
        if not question_text:
            continue

        q_type = raw.get("type", "theory")
        try:
            q_type = QuestionType(q_type)
        except ValueError:
            q_type = QuestionType.THEORY

        difficulty = raw.get("difficulty", 2)
        try:
            difficulty = Difficulty(difficulty)
        except ValueError:
            difficulty = Difficulty.MEDIUM

        answer = raw.get("answer", "")

        data = QuestionCreate(
            question=question_text,
            answer=answer,
            type=q_type,
            difficulty=difficulty,
            company=req.company,
            role=req.role,
            source_text=req.text[:2000],
        )

        q, is_new = db.upsert_question(data)
        if is_new:
            new_count += 1
            # Auto-generate answer if not provided
            if not answer:
                try:
                    answer = await generate_answer(question_text, q_type.value)
                    db.update_question(q.id, {"answer": answer})
                    q = db.get_question(q.id)
                except Exception:
                    pass
        else:
            update_count += 1

        result_questions.append(q)

    return ExtractResponse(
        questions_found=len(raw_questions),
        questions_new=new_count,
        questions_updated=update_count,
        questions=result_questions,
    )
