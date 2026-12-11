import json
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

os.chdir(Path(__file__).parent)
ARTICLES = Path("data/articles")
REMOVED = Path("data/removed")


def saved() -> dict[str, str | None]:
    return {p.stem: json.loads(p.read_text(encoding="utf-8"))["lastmod"]
            for p in ARTICLES.glob("*.json")}


def run(script: str) -> None:
    subprocess.run([sys.executable, script], check=True)


print("Update started", datetime.now().isoformat(timespec="seconds"), flush=True)
before = saved()
run("crawl_sitemap.py")
pages = json.loads(Path("data/urls.json").read_text(encoding="utf-8"))
live = {re.search(r"/articles/(\d+)", p["url"]).group(1): p["lastmod"] for p in pages}

# Safety: a broken sitemap must not wipe the knowledge base
if len(live) < len(before) * 0.8:
    sys.exit("Sitemap looks too small. Nothing was removed.")

run("fetch_articles.py")

REMOVED.mkdir(exist_ok=True)
removed = [i for i in before if i not in live]
for article_id in removed:
    (ARTICLES / f"{article_id}.json").replace(REMOVED / f"{article_id}.json")

after = saved()
print("Added:", len(after.keys() - before.keys()))
print("Updated:", sum(1 for i in after if i in before and after[i] != before[i]))
print("Removed:", len(removed))
print("Missing or out of date:", sum(1 for i in live if after.get(i) != live[i]))

run("build_index.py")
run("embed.py")