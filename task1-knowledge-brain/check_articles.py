import json
from pathlib import Path

for path in sorted(Path("data/articles").glob("*.json")):
    article = json.loads(path.read_text(encoding="utf-8"))
    print(f"\n{article['title']}")
    print(f"{len(article['text'])} chars, {len(article['images'])} images")
    print(article["text"][:150].replace("\n", " "))