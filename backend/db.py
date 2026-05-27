from __future__ import annotations

import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from .models import (
    Category,
    Difficulty,
    Question,
    QuestionCreate,
    QuestionType,
    Stats,
    StudyStatus,
)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _row_to_question(row: sqlite3.Row, tags: list[str] | None = None) -> Question:
    return Question(
        id=row["id"],
        question=row["question"],
        answer=row["answer"],
        type=QuestionType(row["type"]),
        difficulty=Difficulty(row["difficulty"]),
        company=row["company"],
        role=row["role"],
        frequency=row["frequency"],
        status=StudyStatus(row["status"]),
        tags=tags or [],
        source_text=row["source_text"],
        created_at=datetime.fromisoformat(row["created_at"]),
        updated_at=datetime.fromisoformat(row["updated_at"]),
    )


class Database:
    def __init__(self, db_path: str = "data/interview.db"):
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.execute("PRAGMA foreign_keys=ON")
        self._create_tables()

    def _create_tables(self):
        self.conn.executescript("""
            CREATE TABLE IF NOT EXISTS questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question TEXT NOT NULL UNIQUE,
                answer TEXT,
                type TEXT NOT NULL DEFAULT 'theory',
                difficulty INTEGER NOT NULL DEFAULT 2,
                company TEXT,
                role TEXT,
                frequency INTEGER NOT NULL DEFAULT 1,
                status TEXT NOT NULL DEFAULT 'new',
                source_text TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS tags (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE
            );

            CREATE TABLE IF NOT EXISTS question_tags (
                question_id INTEGER NOT NULL REFERENCES questions(id) ON DELETE CASCADE,
                tag_id INTEGER NOT NULL REFERENCES tags(id) ON DELETE CASCADE,
                PRIMARY KEY (question_id, tag_id)
            );

            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                parent_id INTEGER REFERENCES categories(id) ON DELETE CASCADE,
                sort_order INTEGER NOT NULL DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS question_categories (
                question_id INTEGER NOT NULL REFERENCES questions(id) ON DELETE CASCADE,
                category_id INTEGER NOT NULL REFERENCES categories(id) ON DELETE CASCADE,
                PRIMARY KEY (question_id, category_id)
            );

            CREATE INDEX IF NOT EXISTS idx_questions_company ON questions(company);
            CREATE INDEX IF NOT EXISTS idx_questions_status ON questions(status);
            CREATE INDEX IF NOT EXISTS idx_questions_type ON questions(type);
            CREATE INDEX IF NOT EXISTS idx_questions_difficulty ON questions(difficulty);
        """)
        self.conn.commit()

    # ── Tag helpers ─────────────────────────────────────────────────────

    def _ensure_tags(self, tag_names: list[str]) -> list[int]:
        tag_ids = []
        for name in tag_names:
            name = name.strip()
            if not name:
                continue
            row = self.conn.execute("SELECT id FROM tags WHERE name = ?", (name,)).fetchone()
            if row:
                tag_ids.append(row["id"])
            else:
                cur = self.conn.execute("INSERT INTO tags (name) VALUES (?)", (name,))
                tag_ids.append(cur.lastrowid)
        self.conn.commit()
        return tag_ids

    def _set_question_tags(self, question_id: int, tag_names: list[str]):
        self.conn.execute("DELETE FROM question_tags WHERE question_id = ?", (question_id,))
        tag_ids = self._ensure_tags(tag_names)
        for tag_id in tag_ids:
            self.conn.execute(
                "INSERT OR IGNORE INTO question_tags (question_id, tag_id) VALUES (?, ?)",
                (question_id, tag_id),
            )
        self.conn.commit()

    def _get_question_tags(self, question_id: int) -> list[str]:
        rows = self.conn.execute(
            """SELECT t.name FROM tags t
               JOIN question_tags qt ON qt.tag_id = t.id
               WHERE qt.question_id = ?""",
            (question_id,),
        ).fetchall()
        return [r["name"] for r in rows]

    # ── Question CRUD ───────────────────────────────────────────────────

    def get_question(self, question_id: int) -> Optional[Question]:
        row = self.conn.execute("SELECT * FROM questions WHERE id = ?", (question_id,)).fetchone()
        if not row:
            return None
        tags = self._get_question_tags(question_id)
        return _row_to_question(row, tags)

    def list_questions(
        self,
        keyword: Optional[str] = None,
        status: Optional[StudyStatus] = None,
        question_type: Optional[QuestionType] = None,
        difficulty: Optional[Difficulty] = None,
        company: Optional[str] = None,
        tag: Optional[str] = None,
        min_frequency: int = 0,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[Question], int]:
        conditions = []
        params: list = []

        if keyword:
            conditions.append("(q.question LIKE ? OR q.answer LIKE ?)")
            params.extend([f"%{keyword}%", f"%{keyword}%"])
        if status:
            conditions.append("q.status = ?")
            params.append(status.value)
        if question_type:
            conditions.append("q.type = ?")
            params.append(question_type.value)
        if difficulty:
            conditions.append("q.difficulty = ?")
            params.append(difficulty.value)
        if company:
            conditions.append("q.company LIKE ?")
            params.append(f"%{company}%")
        if min_frequency > 0:
            conditions.append("q.frequency >= ?")
            params.append(min_frequency)
        if tag:
            conditions.append(
                "q.id IN (SELECT qt.question_id FROM question_tags qt "
                "JOIN tags t ON t.id = qt.tag_id WHERE t.name = ?)"
            )
            params.append(tag)

        where = " AND ".join(conditions) if conditions else "1=1"

        count_row = self.conn.execute(
            f"SELECT COUNT(*) as cnt FROM questions q WHERE {where}", params
        ).fetchone()
        total = count_row["cnt"]

        offset = (page - 1) * page_size
        rows = self.conn.execute(
            f"""SELECT q.* FROM questions q
                WHERE {where}
                ORDER BY q.frequency DESC, q.updated_at DESC
                LIMIT ? OFFSET ?""",
            params + [page_size, offset],
        ).fetchall()

        questions = []
        for row in rows:
            tags = self._get_question_tags(row["id"])
            q = _row_to_question(row, tags)
            questions.append(q)

        return questions, total

    def create_question(self, data: QuestionCreate) -> Question:
        now = _now()
        cur = self.conn.execute(
            """INSERT INTO questions (question, answer, type, difficulty, company, role, frequency, status, source_text, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, 1, 'new', ?, ?, ?)""",
            (data.question, data.answer, data.type.value, data.difficulty.value,
             data.company, data.role, data.source_text, now, now),
        )
        qid = cur.lastrowid
        if data.tags:
            self._set_question_tags(qid, data.tags)
        self.conn.commit()
        return self.get_question(qid)

    def update_question(self, question_id: int, updates: dict) -> Optional[Question]:
        sets = []
        params = []
        for key, val in updates.items():
            if val is None:
                continue
            if key == "tags":
                self._set_question_tags(question_id, val)
                continue
            if hasattr(val, "value"):
                val = val.value
            sets.append(f"{key} = ?")
            params.append(val)

        if sets:
            sets.append("updated_at = ?")
            params.append(_now())
            params.append(question_id)
            self.conn.execute(
                f"UPDATE questions SET {', '.join(sets)} WHERE id = ?", params
            )
            self.conn.commit()

        return self.get_question(question_id)

    def delete_question(self, question_id: int) -> bool:
        cur = self.conn.execute("DELETE FROM questions WHERE id = ?", (question_id,))
        self.conn.commit()
        return cur.rowcount > 0

    # ── Dedup ───────────────────────────────────────────────────────────

    @staticmethod
    def _tokenize(text: str) -> set[str]:
        text = text.lower()
        text = re.sub(r"[^\w一-鿿]", "", text)
        tokens = set()
        for i in range(len(text) - 1):
            tokens.add(text[i : i + 2])
        return tokens

    @staticmethod
    def _jaccard(a: set, b: set) -> float:
        if not a and not b:
            return 0.0
        return len(a & b) / len(a | b)

    def find_similar(self, question_text: str, threshold: float = 0.4) -> Optional[Question]:
        new_tokens = self._tokenize(question_text)
        rows = self.conn.execute("SELECT * FROM questions").fetchall()
        best_score = 0.0
        best_row = None
        for row in rows:
            existing_tokens = self._tokenize(row["question"])
            score = self._jaccard(new_tokens, existing_tokens)
            if score > best_score:
                best_score = score
                best_row = row
        if best_score >= threshold and best_row:
            tags = self._get_question_tags(best_row["id"])
            return _row_to_question(best_row, tags)
        return None

    def upsert_question(self, data: QuestionCreate, dedup_threshold: float = 0.4) -> tuple[Question, bool]:
        existing = self.find_similar(data.question, dedup_threshold)
        if existing:
            self.conn.execute(
                "UPDATE questions SET frequency = frequency + 1, updated_at = ? WHERE id = ?",
                (_now(), existing.id),
            )
            self.conn.commit()
            return self.get_question(existing.id), False
        else:
            return self.create_question(data), True

    # ── Tags ────────────────────────────────────────────────────────────

    def list_tags(self) -> list[dict]:
        rows = self.conn.execute(
            """SELECT t.id, t.name, COUNT(qt.question_id) as question_count
               FROM tags t LEFT JOIN question_tags qt ON qt.tag_id = t.id
               GROUP BY t.id ORDER BY question_count DESC"""
        ).fetchall()
        return [{"id": r["id"], "name": r["name"], "question_count": r["question_count"]} for r in rows]

    def delete_tag(self, tag_id: int) -> bool:
        cur = self.conn.execute("DELETE FROM tags WHERE id = ?", (tag_id,))
        self.conn.commit()
        return cur.rowcount > 0

    # ── Categories ──────────────────────────────────────────────────────

    def list_categories(self) -> list[Category]:
        rows = self.conn.execute(
            """SELECT c.id, c.name, c.parent_id,
                      COUNT(qc.question_id) as question_count
               FROM categories c
               LEFT JOIN question_categories qc ON qc.category_id = c.id
               GROUP BY c.id ORDER BY c.sort_order, c.id"""
        ).fetchall()

        by_id: dict[int, Category] = {}
        roots: list[Category] = []
        for r in rows:
            cat = Category(
                id=r["id"],
                name=r["name"],
                parent_id=r["parent_id"],
                question_count=r["question_count"],
            )
            by_id[cat.id] = cat
        for cat in by_id.values():
            if cat.parent_id and cat.parent_id in by_id:
                by_id[cat.parent_id].children.append(cat)
            else:
                roots.append(cat)
        return roots

    def create_category(self, name: str, parent_id: Optional[int] = None) -> Category:
        cur = self.conn.execute(
            "INSERT INTO categories (name, parent_id) VALUES (?, ?)", (name, parent_id)
        )
        self.conn.commit()
        return Category(id=cur.lastrowid, name=name, parent_id=parent_id)

    def update_category(self, category_id: int, name: Optional[str] = None, parent_id: Optional[int] = None) -> bool:
        sets = []
        params = []
        if name is not None:
            sets.append("name = ?")
            params.append(name)
        if parent_id is not None:
            sets.append("parent_id = ?")
            params.append(parent_id)
        if not sets:
            return False
        params.append(category_id)
        self.conn.execute(f"UPDATE categories SET {', '.join(sets)} WHERE id = ?", params)
        self.conn.commit()
        return True

    def delete_category(self, category_id: int) -> bool:
        cur = self.conn.execute("DELETE FROM categories WHERE id = ?", (category_id,))
        self.conn.commit()
        return cur.rowcount > 0

    def assign_category(self, question_id: int, category_id: int):
        self.conn.execute(
            "INSERT OR IGNORE INTO question_categories (question_id, category_id) VALUES (?, ?)",
            (question_id, category_id),
        )
        self.conn.commit()

    def remove_category(self, question_id: int, category_id: int):
        self.conn.execute(
            "DELETE FROM question_categories WHERE question_id = ? AND category_id = ?",
            (question_id, category_id),
        )
        self.conn.commit()

    # ── Stats ───────────────────────────────────────────────────────────

    def get_stats(self, limit: int = 10) -> Stats:
        total = self.conn.execute("SELECT COUNT(*) as cnt FROM questions").fetchone()["cnt"]

        by_status = {}
        for r in self.conn.execute("SELECT status, COUNT(*) as cnt FROM questions GROUP BY status"):
            by_status[r["status"]] = r["cnt"]

        by_type = {}
        for r in self.conn.execute("SELECT type, COUNT(*) as cnt FROM questions GROUP BY type"):
            by_type[r["type"]] = r["cnt"]

        by_difficulty = {}
        for r in self.conn.execute("SELECT difficulty, COUNT(*) as cnt FROM questions GROUP BY difficulty"):
            by_difficulty[str(r["difficulty"])] = r["cnt"]

        top_companies = [
            {"company": r["company"], "count": r["cnt"]}
            for r in self.conn.execute(
                "SELECT company, COUNT(*) as cnt FROM questions WHERE company IS NOT NULL GROUP BY company ORDER BY cnt DESC LIMIT ?",
                (limit,),
            )
        ]

        top_tags = [
            {"tag": r["name"], "count": r["cnt"]}
            for r in self.conn.execute(
                """SELECT t.name, COUNT(qt.question_id) as cnt
                   FROM tags t JOIN question_tags qt ON qt.tag_id = t.id
                   GROUP BY t.id ORDER BY cnt DESC LIMIT ?""",
                (limit,),
            )
        ]

        high_freq_rows = self.conn.execute(
            "SELECT * FROM questions WHERE frequency > 1 ORDER BY frequency DESC LIMIT ?",
            (limit,),
        ).fetchall()
        high_frequency = []
        for r in high_freq_rows:
            tags = self._get_question_tags(r["id"])
            high_frequency.append(_row_to_question(r, tags))

        return Stats(
            total_questions=total,
            by_status=by_status,
            by_type=by_type,
            by_difficulty=by_difficulty,
            top_companies=top_companies,
            top_tags=top_tags,
            high_frequency=high_frequency,
        )
