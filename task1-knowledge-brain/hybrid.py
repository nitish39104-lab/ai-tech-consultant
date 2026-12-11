import sqlite3

import numpy as np
from fastembed import TextEmbedding

from ask import search

Row = tuple[str, str, str]

model = TextEmbedding("BAAI/bge-small-en-v1.5")
vectors = np.load("data/vectors.npy")
db = sqlite3.connect("data/knowledge.db")
rows = db.execute("SELECT title, url, text FROM chunks "
                  "WHERE url NOT LIKE 'expert://%' ORDER BY rowid").fetchall()
db.close()
assert len(vectors) == len(rows), "Index changed: run embed.py again"


def hybrid_search(question: str, limit: int = 6) -> list[Row]:
    query = next(iter(model.query_embed(question)))
    meaning = [rows[i] for i in np.argsort(vectors @ query)[::-1][:20]]
    keyword = search(question, 20)

    scores: dict[Row, float] = {}
    for ranking in (keyword, meaning):
        for rank, row in enumerate(ranking):
            scores[row] = scores.get(row, 0) + 1 / (60 + rank)
    ranked = sorted(scores, key=scores.__getitem__, reverse=True)

    # Approved expert answers that match well go first
    experts = [r for r in keyword[:3] if r[1].startswith("expert://")]
    return (experts + [r for r in ranked if r not in experts])[:limit]