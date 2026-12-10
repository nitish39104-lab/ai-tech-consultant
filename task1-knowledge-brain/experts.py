import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

QUESTIONS = Path("data/escalations.jsonl")
ANSWERS = Path("data/expert_answers.jsonl")
router = APIRouter()


class Escalation(BaseModel):
    question: str = Field(min_length=3)


class Resolution(Escalation):
    answer: str = Field(min_length=3)
    expert: str = Field(min_length=2)


def read(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def append(path: Path, record: dict) -> None:
    path.parent.mkdir(exist_ok=True)
    with path.open("a", encoding="utf-8") as file:
        file.write(json.dumps(record) + "\n")


def index(record: dict) -> None:
    db = sqlite3.connect("data/knowledge.db")
    with db:
        db.execute("INSERT INTO chunks VALUES (?, ?, ?, ?)",
                   (record["question"], "Expert answer", record["answer"],
                    f"expert://{record['id']}"))
    db.close()


def index_all() -> None:
    """Put expert answers back after the index is rebuilt."""
    for record in read(ANSWERS):
        index(record)


def open_questions() -> list[str]:
    done = {r["question"] for r in read(ANSWERS)}
    return list(dict.fromkeys(r["question"] for r in read(QUESTIONS) if r["question"] not in done))


@router.get("/escalations")
def list_open() -> list[str]:
    return open_questions()


@router.post("/escalations")
def create(body: Escalation) -> dict[str, str]:
    append(QUESTIONS, {"question": body.question})
    return {"status": "open"}


@router.post("/escalations/resolve")
def resolve(body: Resolution) -> dict[str, str]:
    if body.question not in open_questions():
        raise HTTPException(404, "No open task for this question")
    record = body.model_dump() | {
        "id": len(read(ANSWERS)) + 1,
        "approved_at": datetime.now(timezone.utc).isoformat(),
    }
    append(ANSWERS, record)
    index(record)
    return {"status": "resolved"}