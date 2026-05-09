"""
Quick demo: search Alibaba, TradeKey, and Kompass in parallel.

Usage:
    pip install -e .
    SCRAPERAPI_KEY=your_key python example.py
"""

import asyncio
from b2b_scrapers import DemoScraperService


async def main():
    query = "leather jacket wholesale"
    print(f"Searching for: {query}\n")

    results = await DemoScraperService.search_all(query, max_results=5)

    for r in results:
        source = r.get("source", "?")
        name = r.get("product_name") or r.get("rfq_title") or r.get("company_name", "")
        url = r.get("product_url") or r.get("rfq_url") or r.get("company_url", "")
        print(f"[{source}] {name}")
        print(f"        {url}\n")


if __name__ == "__main__":
    asyncio.run(main())
