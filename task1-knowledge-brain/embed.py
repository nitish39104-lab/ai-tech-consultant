import hashlib
import sqlite3
from pathlib import Path

import numpy as np
from fastembed import TextEmbedding

BATCH = 200
CACHE = Path("data/vector_parts")
CACHE.mkdir(exist_ok=True)

db = sqlite3.connect("data/knowledge.db")
rows = db.execute("SELECT title, heading, text FROM chunks ORDER BY rowid").fetchall()
texts = ["\n".join(row) for row in rows]
model = TextEmbedding("BAAI/bge-small-en-v1.5")

parts = []
for start in range(0, len(texts), BATCH):
    batch = texts[start:start + BATCH]
    path = CACHE / (hashlib.sha256("\0".join(batch).encode()).hexdigest() + ".npy")
    if not path.exists():  # skip batches already done
        np.save(path, np.array(list(model.embed(batch, batch_size=16))))
    parts.append(np.load(path))
    print(f"{start + len(batch)}/{len(texts)} done", flush=True)

np.save("data/vectors.npy", np.vstack(parts))
print("Saved vectors:", len(texts))