from playwright.async_api import async_playwright
from bs4 import BeautifulSoup
from typing import List
from ..utils.helpers import parse_date
from ..models.investigation import TimelineEntry
from ..utils.logger import logger
from ..config import USER_AGENT, RATE_LIMIT_DELAY
import asyncio

class TimelineTracer:
    async def trace(self, query: str) -> List[TimelineEntry]:
        """Scrape DuckDuckGo (reliable free alternative) for earliest publication dates."""
        timeline = []
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(user_agent=USER_AGENT)
            page = await context.new_page()
            
            await page.goto(f"https://html.duckduckgo.com/html/?q={query.replace(' ', '+')}+news", wait_until="networkidle")
            await asyncio.sleep(RATE_LIMIT_DELAY)
            
            html = await page.content()
            soup = BeautifulSoup(html, "html.parser")
            
            for result in soup.select(".result"):
                title = result.select_one(".result__title")
                snippet = result.select_one(".result__snippet")
                url_tag = result.select_one(".result__url")
                if title and snippet:
                    date_str = "Unknown"
                    # Simple date heuristic from snippet
                    possible_date = parse_date(snippet.text[:200])
                    if possible_date:
                        date_str = possible_date.strftime("%Y-%m-%d")
                    
                    timeline.append(TimelineEntry(
                        source=title.text.strip()[:100],
                        date=date_str,
                        url=url_tag.text.strip() if url_tag else "N/A",
                        snippet=snippet.text.strip()[:200]
                    ))
            
            await browser.close()
        
        # Sort chronologically
        timeline.sort(key=lambda x: parse_date(x.date) or datetime.min)
        logger.info("Timeline traced", results=len(timeline))
        return timeline[:15]