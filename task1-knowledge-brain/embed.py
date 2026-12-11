import hashlib
import pickle
import sqlite3
import sys
from pathlib import Path

import numpy as np
from fastembed import TextEmbedding

CACHE = Path("data/vector_cache.pkl")

db = sqlite3.connect("data/knowledge.db")
rows = db.execute("SELECT title, heading, text FROM chunks "
                  "WHERE url NOT LIKE 'expert://%' ORDER BY rowid").fetchall()
texts = ["\n".join(row) for row in rows]
keys = [hashlib.sha256(text.encode()).hexdigest() for text in texts]
cache = pickle.loads(CACHE.read_bytes()) if CACHE.exists() else {}

if "--seed" in sys.argv:  # one time: reuse the vectors you already have
    old = np.load("data/vectors.npy")
    assert len(old) == len(keys), "Vectors do not match the index"
    cache = dict(zip(keys, old))
    CACHE.write_bytes(pickle.dumps(cache))

missing = list({k: t for k, t in zip(keys, texts) if k not in cache}.items())
print("New chunks to embed:", len(missing))
if missing:
    model = TextEmbedding("BAAI/bge-small-en-v1.5")
    for start in range(0, len(missing), 200):
        batch = missing[start:start + 200]
        vectors = model.embed([text for _, text in batch], batch_size=16)
        cache.update(zip((key for key, _ in batch), vectors))
        CACHE.write_bytes(pickle.dumps(cache))
        print(f"{start + len(batch)}/{len(missing)} done", flush=True)

np.save("data/vectors.npy", np.array([cache[k] for k in keys]))
print("Saved vectors:", len(keys))