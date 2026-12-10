import sqlite3

import numpy as np
from fastembed import TextEmbedding

db = sqlite3.connect("data/knowledge.db")
rows = db.execute("SELECT title, heading, text FROM chunks ORDER BY rowid").fetchall()

model = TextEmbedding("BAAI/bge-small-en-v1.5")
vectors = np.array(list(model.embed(["\n".join(row) for row in rows])))
np.save("data/vectors.npy", vectors)
print("Saved vectors:", len(vectors))