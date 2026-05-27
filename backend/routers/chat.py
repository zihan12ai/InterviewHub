from __future__ import annotations

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

from ..auth import get_current_user
from ..db import Database
from ..llm import coach_chat
from ..models import ChatRequest

router = APIRouter(prefix="/api/chat", tags=["chat"])


def get_db() -> Database:
    from ..main import db
    return db


@router.post("/stream")
async def chat_stream(
    req: ChatRequest,
    question_id: int | None = None,
    db: Database = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    question_text = req.message
    if question_id:
        q = db.get_question(question_id)
        if q:
            question_text = f"[{q.question}]\n\n{req.message}"

    async def event_stream():
        async for chunk in coach_chat(
            question=question_text,
            user_message=req.message,
            action=req.action,
            history=req.history,
        ):
            yield f"data: {chunk}\n\n"
        yield "data: [DONE]\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
