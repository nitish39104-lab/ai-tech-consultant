import asyncio
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser

import httpx
from bs4 import BeautifulSoup

URLS = Path("data/urls.json")
OUT = Path("data/articles")
LIMIT = None
DELAY = 1.5  # seconds between requests
AGENT = "KnowledgeBrain-StudentProject/0.1"


async def fetch(client: httpx.AsyncClient, url: str) -> str:
    """Download a page, retrying temporary failures."""
    for attempt in range(3):
        try:
            response = await client.get(url)
            if response.status_code != 429 and response.status_code < 500:
                response.raise_for_status()
                return response.text
        except httpx.TransportError:
            pass
        await asyncio.sleep(2 ** (attempt + 1))
    raise RuntimeError("failed after 3 attempts")


def parse(html: str, url: str) -> dict:
    soup = BeautifulSoup(html, "lxml")
    body = soup.select_one("#article-body, .article-body, article")
    if body is None:
        raise ValueError("article body not found")

    meta = soup.select_one('meta[property="og:title"]')
    title = meta["content"] if meta else soup.title.get_text(strip=True)
    raw_html = str(body)

    images: list[str] = []
    for img in body.find_all("img"):
        src = img.get("src") or img.get("data-src")
        if src and not src.startswith("data:"):
            images.append(urljoin(url, src))
            img.replace_with(f" [IMAGE {len(images)}] ")  # remember its position

    text = body.get_text("\n", strip=True)
    return {
        "url": url,
        "title": title,
        "text": text,
        "images": images,
        "html": raw_html,
        "hash": hashlib.sha256(raw_html.encode()).hexdigest(),
    }


async def main() -> None:
    pages = json.loads(URLS.read_text(encoding="utf-8"))[:LIMIT]
    OUT.mkdir(parents=True, exist_ok=True)

    async with httpx.AsyncClient(headers={"User-Agent": AGENT}, timeout=30,
                                 follow_redirects=True) as client:
        robots = RobotFileParser()
        reply = await client.get(urljoin(pages[0]["url"], "/robots.txt"))
        robots.parse(reply.text.splitlines() if reply.is_success else [])

        for page in pages:
            url = page["url"]
            path = OUT / f"{re.search(r'/articles/(\d+)', url).group(1)}.json"

            # Resume: skip articles already saved and unchanged
            if path.exists():
                old = json.loads(path.read_text(encoding="utf-8"))
                if old["lastmod"] == page["lastmod"]:
                    print("SKIP", url)
                    continue

            if not robots.can_fetch(AGENT, url):
                print("BLOCKED by robots.txt", url)
                continue

            try:
                article = parse(await fetch(client, url), url)
                article["lastmod"] = page["lastmod"]
                path.write_text(json.dumps(article, indent=2), encoding="utf-8")
                print(f"OK {article['title']} | {len(article['text'])} chars, "
                      f"{len(article['images'])} images")
            except Exception as error:  # one bad page must not stop the job
                print("FAIL", url, error)
            await asyncio.sleep(DELAY)


if __name__ == "__main__":
    asyncio.run(main())
