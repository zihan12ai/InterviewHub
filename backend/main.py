from __future__ import annotations

import os
import sys
from contextlib import asynccontextmanager
from pathlib import Path

import yaml
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

# Load .env from project root
project_root = Path(__file__).parent.parent
load_dotenv(project_root / ".env")

# Load config
config_path = project_root / "config.yaml"
if config_path.exists():
    with open(config_path) as f:
        config = yaml.safe_load(f)
else:
    config = {"database": {"path": "data/interview.db"}, "processing": {"dedup_threshold": 0.4}}

db_path = str(project_root / config["database"]["path"])

# Import after env is loaded
from .db import Database
from .routers import auth, categories, chat, extract, questions

db: Database = None  # type: ignore


@asynccontextmanager
async def lifespan(app: FastAPI):
    global db
    db = Database(db_path)
    yield
    db.conn.close()


app = FastAPI(
    title="InterviewHub",
    description="面经闪卡知识库 - 从面试经验中积累题库，用 AI 辅导学习",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(auth.router)
app.include_router(questions.router)
app.include_router(extract.router)
app.include_router(categories.router)
app.include_router(chat.router)


@app.get("/api/health")
async def health():
    return {"status": "ok", "version": "1.0.0"}


# Serve frontend static files (after build)
frontend_dist = project_root / "frontend" / "dist"
if frontend_dist.exists():
    app.mount("/", StaticFiles(directory=str(frontend_dist), html=True), name="frontend")


def main():
    import uvicorn

    port = int(os.getenv("PORT", "8080"))
    uvicorn.run("backend.main:app", host="0.0.0.0", port=port, reload=True)


if __name__ == "__main__":
    main()
