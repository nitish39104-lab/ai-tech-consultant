import re
import sqlite3
import sys

STOP = {"how", "do", "i", "a", "an", "the", "to", "can", "is", "my", "of", "in", "what", "are", "for"}

question = " ".join(sys.argv[1:])
words = [w for w in re.findall(r"\w+", question.lower()) if w not in STOP]
if not words:
    sys.exit("Type a question with at least one keyword.")

db = sqlite3.connect("data/knowledge.db")
rows = db.execute(
    "SELECT title, url, text FROM chunks WHERE chunks MATCH ? ORDER BY bm25(chunks) LIMIT 3",
    (" OR ".join(f'"{w}"' for w in words),),
).fetchall()

for title, url, text in rows:
    print(f"\n{title}\n{url}\n{text[:250]}")