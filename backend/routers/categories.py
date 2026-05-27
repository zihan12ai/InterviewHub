from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from ..auth import require_admin
from ..db import Database
from ..models import Category, CategoryCreate, CategoryUpdate, TagCreate

router = APIRouter(prefix="/api", tags=["categories"])


def get_db() -> Database:
    from ..main import db
    return db


# ── Categories ──────────────────────────────────────────────────────────

@router.get("/categories", response_model=list[Category])
async def list_categories(db: Database = Depends(get_db)):
    return db.list_categories()


@router.post("/categories", response_model=Category, status_code=201)
async def create_category(
    data: CategoryCreate,
    db: Database = Depends(get_db),
    user: dict = Depends(require_admin),
):
    return db.create_category(data.name, data.parent_id)


@router.put("/categories/{category_id}")
async def update_category(
    category_id: int,
    data: CategoryUpdate,
    db: Database = Depends(get_db),
    user: dict = Depends(require_admin),
):
    if not db.update_category(category_id, data.name, data.parent_id):
        raise HTTPException(status_code=404, detail="分类不存在")
    return {"ok": True}


@router.delete("/categories/{category_id}")
async def delete_category(
    category_id: int,
    db: Database = Depends(get_db),
    user: dict = Depends(require_admin),
):
    if not db.delete_category(category_id):
        raise HTTPException(status_code=404, detail="分类不存在")
    return {"ok": True}


# ── Tags ────────────────────────────────────────────────────────────────

@router.get("/tags")
async def list_tags(db: Database = Depends(get_db)):
    return db.list_tags()


@router.delete("/tags/{tag_id}")
async def delete_tag(
    tag_id: int,
    db: Database = Depends(get_db),
    user: dict = Depends(require_admin),
):
    if not db.delete_tag(tag_id):
        raise HTTPException(status_code=404, detail="标签不存在")
    return {"ok": True}
