import sqlite3

import numpy as np
from fastembed import TextEmbedding

from ask import search

model = TextEmbedding("BAAI/bge-small-en-v1.5")
vectors = np.load("data/vectors.npy")
db = sqlite3.connect("data/knowledge.db")
rows = db.execute("SELECT title, url, text FROM chunks ORDER BY rowid").fetchall()


def hybrid_search(question: str, limit: int = 6) -> list[tuple[str, str, str]]:
    query = next(iter(model.query_embed(question)))
    meaning = [rows[i] for i in np.argsort(vectors @ query)[::-1][:20]]
    keyword = search(question, 20)

    # Combine both rankings: chunks ranked high in either list score more
    scores: dict[tuple[str, str, str], float] = {}
    for ranking in (keyword, meaning):
        for rank, row in enumerate(ranking):
            scores[row] = scores.get(row, 0) + 1 / (60 + rank)
    return sorted(scores, key=scores.__getitem__, reverse=True)[:limit]