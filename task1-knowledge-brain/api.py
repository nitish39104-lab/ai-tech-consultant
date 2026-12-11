import logging

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from ask import ask
from hybrid import hybrid_search

app = FastAPI(title="Knowledge Brain API")


class Question(BaseModel):
    question: str = Field(min_length=3, max_length=2000)


class Source(BaseModel):
    title: str
    url: str
    text: str


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/search")
def search_articles(body: Question) -> list[Source]:
    return [Source(title=t, url=u, text=x) for t, u, x in hybrid_search(body.question)]


@app.post("/query")
async def query(body: Question) -> dict:
    try:
        return await ask(body.question)
    except Exception:
        logging.exception("query failed")
        raise HTTPException(503, "Answer service unavailable")
from experts import router
app.include_router(router)
