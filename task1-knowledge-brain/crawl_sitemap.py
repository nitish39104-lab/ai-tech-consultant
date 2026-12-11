import asyncio
import json
from pathlib import Path

import httpx
from bs4 import BeautifulSoup

SITEMAP_URL = "https://support.brilliantdirectories.com/support/sitemap.xml"
OUTPUT = Path("data/urls.json")

Page = dict[str, str | None]


async def read_sitemap(client: httpx.AsyncClient, url: str) -> list[Page]:
    response = await client.get(url)
    response.raise_for_status()
    soup = BeautifulSoup(response.content, "xml")
    pages: list[Page] = []

    # Some sitemaps only list other sitemaps, so follow each one
    if soup.find("sitemapindex"):
        for child in soup.find_all("loc"):
            await asyncio.sleep(1)  # be polite to the server
            pages += await read_sitemap(client, child.text.strip())
        return pages

    for item in soup.find_all("url"):
        loc = item.find("loc")
        lastmod = item.find("lastmod")
        if loc:
            pages.append({
                "url": loc.text.strip(),
                "lastmod": lastmod.text.strip() if lastmod else None,
            })
    return pages


async def main() -> None:
    headers = {"User-Agent": "KnowledgeBrain-StudentProject/0.1"}
    async with httpx.AsyncClient(headers=headers, timeout=30, follow_redirects=True, transport=httpx.AsyncHTTPTransport(retries=3)) as client:
        pages = await read_sitemap(client, SITEMAP_URL)

    unique = {page["url"]: page for page in pages}  # removes duplicates
    articles = [p for url, p in unique.items() if "/solutions/articles/" in url]

    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(json.dumps(articles, indent=2), encoding="utf-8")

    print(f"All links: {len(unique)}")
    print(f"Article links: {len(articles)}")
    print(f"Articles with a last-modified date: {sum(1 for p in articles if p['lastmod'])}")
    for url in list(unique)[:5]:
        print(url)


if __name__ == "__main__":
    asyncio.run(main())
