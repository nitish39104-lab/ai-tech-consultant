import json
import re
import sqlite3
from pathlib import Path

from bs4 import BeautifulSoup

MAX_CHARS = 1200


def to_lines(html: str) -> list[str]:
    soup = BeautifulSoup(html, "lxml")
    number = 0
    for img in soup.find_all("img"):
        src = img.get("src") or img.get("data-src")
        if src and not src.startswith("data:"):
            number += 1
            img.replace_with(f" [IMAGE {number}] ")
    for heading in soup.find_all(["h1", "h2", "h3", "h4"]):
        heading.replace_with(f"## {heading.get_text(' ', strip=True)}")
    text = soup.get_text("\n", strip=True)
    return re.sub(r"Link:\s*https?://\S+", "", text).splitlines()


def chunk(lines: list[str]) -> list[tuple[str, str]]:
    """Split at headings first, then by size."""
    chunks: list[tuple[str, str]] = []
    heading, current = "", []
    for line in lines:
        is_heading = line.startswith("## ")
        too_big = sum(len(x) for x in current) + len(line) > MAX_CHARS
        if current and (is_heading or too_big):
            chunks.append((heading, "\n".join(current)))
            current = [] if is_heading else current[-2:]  # small overlap
        if is_heading:
            heading = line[3:]
        if line.strip():
            current.append(line)
    if current:
        chunks.append((heading, "\n".join(current)))
    return chunks


db = sqlite3.connect("data/knowledge.db")
db.execute("DROP TABLE IF EXISTS chunks")
db.execute("CREATE VIRTUAL TABLE chunks USING fts5"
           "(title, heading, text, url UNINDEXED, tokenize='porter unicode61')")

for path in Path("data/articles").glob("*.json"):
    article = json.loads(path.read_text(encoding="utf-8"))
    for heading, text in chunk(to_lines(article["html"])):
        db.execute("INSERT INTO chunks VALUES (?, ?, ?, ?)",
                   (article["title"], heading, text, article["url"]))
db.commit()
print("Chunks:", db.execute("SELECT COUNT(*) FROM chunks").fetchone()[0])
from experts import index_all
index_all()

from images import index_images
index_images()
