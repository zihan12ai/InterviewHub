"""Import questions from iface JSON files and FindInterviewRepo SQLite database."""

import json
import sqlite3
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, ".")

from backend.db import Database
from backend.models import QuestionCreate, QuestionType, Difficulty

# Type mapping
TYPE_MAP = {
    "theory": QuestionType.THEORY,
    "coding": QuestionType.CODING,
    "system_design": QuestionType.SYSTEM_DESIGN,
    "behavioral": QuestionType.BEHAVIORAL,
    "project": QuestionType.PROJECT,
    "experience": QuestionType.EXPERIENCE,
    "algorithm": QuestionType.CODING,
    "scenario": QuestionType.THEORY,
    "handwriting": QuestionType.CODING,
    "unknown": QuestionType.THEORY,
}

# Module to tag mapping for iface
MODULE_TAGS = {
    "JavaScript 基础": ["JavaScript"],
    "React": ["React"],
    "CSS": ["CSS"],
    "TypeScript": ["TypeScript"],
    "计算机网络": ["网络"],
    "性能优化": ["性能优化"],
    "前端工程化": ["工程化"],
    "手写题": ["手写题"],
    "Go 基础": ["Golang"],
    "Go 并发": ["Golang", "并发"],
    "Go 内存管理": ["Golang", "内存"],
    "Go 工程化": ["Golang", "工程化"],
    "Go Web 开发": ["Golang", "Web"],
    "LLM 基础": ["AI", "LLM"],
    "Prompt Engineering": ["AI", "Prompt"],
    "Agent 架构": ["AI", "Agent"],
    "RAG 与知识库": ["AI", "RAG"],
    "工具调用与工作流": ["AI", "Tools"],
    "评估与上线优化": ["AI", "评估"],
}


def import_iface_json(db: Database):
    """Import questions from iface JSON files."""
    iface_path = Path("D:/projects/iface/public/questions")
    if not iface_path.exists():
        print(f"[跳过] iface 路径不存在: {iface_path}")
        return 0

    count = 0
    for json_file in iface_path.rglob("*.json"):
        print(f"  导入: {json_file.relative_to(iface_path)}")
        with open(json_file, 'r', encoding='utf-8') as f:
            questions = json.load(f)

        for q in questions:
            question_text = q.get("question", "").strip()
            if not question_text:
                continue

            # Get type
            q_type = QuestionType.THEORY
            module = q.get("module", "")
            if "手写" in module or "algorithm" in json_file.name:
                q_type = QuestionType.CODING
            elif "系统设计" in module:
                q_type = QuestionType.SYSTEM_DESIGN

            # Get difficulty
            difficulty = q.get("difficulty", 2)
            if difficulty not in [1, 2, 3]:
                difficulty = 2

            # Get tags from module and tags field
            tags = MODULE_TAGS.get(module, [])
            for tag in q.get("tags", []):
                if tag not in tags:
                    tags.append(tag)

            data = QuestionCreate(
                question=question_text,
                answer=q.get("answer", ""),
                type=q_type,
                difficulty=Difficulty(difficulty),
                tags=tags,
            )

            _, is_new = db.upsert_question(data, dedup_threshold=0.4)
            if is_new:
                count += 1

    return count


def import_findinterview_sqlite(db: Database):
    """Import questions from FindInterviewRepo SQLite database."""
    sqlite_path = Path("D:/projects/FindInterviewRepo/flashcard.db")
    if not sqlite_path.exists():
        print(f"[跳过] FindInterviewRepo 数据库不存在: {sqlite_path}")
        return 0

    src_conn = sqlite3.connect(str(sqlite_path))
    src_conn.row_factory = sqlite3.Row

    count = 0

    # Get all flashcards with their tags
    rows = src_conn.execute("""
        SELECT f.*, GROUP_CONCAT(t.name) as tag_names, GROUP_CONCAT(t.dimension) as tag_dims
        FROM flashcards f
        LEFT JOIN flashcard_tags ft ON f.id = ft.card_id
        LEFT JOIN tags t ON ft.tag_id = t.id
        GROUP BY f.id
    """).fetchall()

    for row in rows:
        question_text = row["question"].strip() if row["question"] else ""
        if not question_text:
            continue

        # Get answer
        answer = row["answer"] or ""

        # Get company and role
        company = row["company"] if row["company"] else None
        role = row["role"] if row["role"] else None

        # Parse tags
        tag_list = []
        q_type = QuestionType.THEORY
        difficulty = 2

        tag_names = row["tag_names"] or ""
        tag_dims = row["tag_dims"] or ""

        if tag_names and tag_dims:
            names = tag_names.split(",")
            dims = tag_dims.split(",")
            for name, dim in zip(names, dims):
                if dim == "tech":
                    tag_list.append(name)
                elif dim == "type":
                    q_type = TYPE_MAP.get(name, QuestionType.THEORY)
                elif dim == "difficulty":
                    diff_map = {"easy": 1, "medium": 2, "hard": 3}
                    difficulty = diff_map.get(name, 2)

        # Get frequency
        frequency = row["frequency"] or 1

        data = QuestionCreate(
            question=question_text,
            answer=answer,
            type=q_type,
            difficulty=Difficulty(difficulty),
            company=company,
            role=role,
            tags=tag_list,
        )

        # Use lower dedup threshold for FindInterviewRepo since it has many similar questions
        _, is_new = db.upsert_question(data, dedup_threshold=0.5)
        if is_new:
            count += 1

    src_conn.close()
    return count


def main():
    print("=" * 50)
    print("  InterviewHub 数据导入")
    print("=" * 50)
    print()

    db = Database("data/interview.db")

    # Import iface questions
    print("[1/2] 导入 iface 题库...")
    iface_count = import_iface_json(db)
    print(f"  导入完成: {iface_count} 道新题")
    print()

    # Import FindInterviewRepo questions
    print("[2/2] 导入 FindInterviewRepo 题库...")
    fir_count = import_findinterview_sqlite(db)
    print(f"  导入完成: {fir_count} 道新题")
    print()

    # Show total
    total = db.list_questions(page_size=1)[1]
    print("=" * 50)
    print(f"  导入完成！数据库中共有 {total} 道题目")
    print("=" * 50)


if __name__ == "__main__":
    main()
