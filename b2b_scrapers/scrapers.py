"""
B2B Platform Scrapers — Demo
Platforms: Alibaba.com, TradeKey.com, Kompass.com

Uses ScraperAPI for reliable HTML retrieval.
Without an API key, falls back to direct search URLs.
"""

import asyncio
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
from urllib.parse import quote_plus

from b2b_scrapers.base_scraper import (
    BaseScraper,
    get_scraperapi_key,
    normalize_url,
    clean_string,
    log_scrape_error,
    try_selectors,
    safe_url,
    retry_fetch,
)

get_api_key = get_scraperapi_key


async def _fetch(url: str, api_key: str = "", render: bool = False, country: str = "") -> Optional[str]:
    return await retry_fetch(url, api_key=api_key, render=render, country=country, module="b2b_scrapers")


# ─────────────────────────────────────────────────────────────────────────────
# 1. ALIBABA.COM
# ─────────────────────────────────────────────────────────────────────────────

class AlibabaScraper:
    """Alibaba.com — world's largest B2B marketplace"""

    BASE = "https://www.alibaba.com/trade/search?SearchText={q}&IndexArea=product_en"

    @staticmethod
    async def search_products(query: str, max_results: int = 20) -> List[Dict]:
        api_key = get_api_key()
        url = AlibabaScraper.BASE.format(q=quote_plus(query))
        html = await _fetch(url, api_key, render=False)
        results = []

        if html:
            soup = BeautifulSoup(html, "html.parser")
            selectors = [
                ".m-gallery-product-item-v2",
                ".J-offer-wrapper",
                ".organic-list-offer-outter",
                "[class*='oVvSg_']",
                ".product-snippet",
            ]
            cards = []
            for sel in selectors:
                cards = soup.select(sel)[:max_results]
                if cards:
                    break

            for card in cards:
                try:
                    title_el = try_selectors(card, [
                        ".elements-title-normal__oSoze",
                        "[data-content='title'] a",
                        "h2 a", "h2", "[class*='title']",
                    ])
                    price_el = try_selectors(card, [
                        ".elements-offer-price-normal__price",
                        ".price-current", "[class*='price']",
                    ])
                    supplier_el = try_selectors(card, [
                        ".elements-supplier-name__matxT",
                        ".company-name", "[class*='supplier']",
                    ])
                    link_el = try_selectors(card, [
                        "[data-content='title'] a[href]", "h2 a[href]", "a[href]",
                    ])
                    img_el = card.select_one("img[src], img[data-src]")

                    title = clean_string(title_el.get_text()) if title_el else ""
                    if not title:
                        continue

                    href = safe_url(link_el.get("href", "") if link_el else "", "https://www.alibaba.com")

                    results.append({
                        "source": "alibaba",
                        "product_name": title[:200],
                        "product_url": href,
                        "price": clean_string(price_el.get_text()) if price_el else None,
                        "supplier_name": clean_string(supplier_el.get_text()) if supplier_el else "Verified Supplier",
                        "supplier_country": "China",
                        "image_url": (img_el.get("src") or img_el.get("data-src")) if img_el else None,
                    })
                except Exception as e:
                    log_scrape_error("alibaba", str(e))

        if not results:
            results = [{
                "source": "alibaba",
                "product_name": f"{query} — Alibaba.com",
                "product_url": url,
                "note": "Add SCRAPERAPI_KEY env var for real results",
            }]

        return results[:max_results]


# ─────────────────────────────────────────────────────────────────────────────
# 2. TRADEKEY.COM
# ─────────────────────────────────────────────────────────────────────────────

class TradeKeyScraper:
    """TradeKey.com — global RFQ (Request for Quotation) platform"""

    BASE = "https://www.tradekey.com/buying-leads/{q}.html"

    @staticmethod
    async def search_rfqs(query: str, country: str = "", max_results: int = 20) -> List[Dict]:
        api_key = get_api_key()
        url = TradeKeyScraper.BASE.format(q=quote_plus(query))
        html = await _fetch(url, api_key)
        results = []

        if html:
            soup = BeautifulSoup(html, "html.parser")
            for card in soup.select(".rfq-list-item, .lead-item, .buying-lead, [class*='rfq']")[:max_results]:
                try:
                    title_el = try_selectors(card, [".rfq-title a", ".rfq-title", ".title", "h3", "[class*='title']"])
                    company_el = try_selectors(card, [".company-name", ".company", "[class*='company']"])
                    country_el = try_selectors(card, [".country", ".location", "[class*='country']"])
                    link_el = try_selectors(card, [".rfq-title a[href]", "a[href]"])

                    title = clean_string(title_el.get_text()) if title_el else ""
                    if not title:
                        continue

                    href = safe_url(link_el.get("href", "") if link_el else "", "https://www.tradekey.com")

                    results.append({
                        "source": "tradekey",
                        "rfq_title": title[:200],
                        "rfq_url": href,
                        "buyer_name": clean_string(company_el.get_text()) if company_el else "Global Buyer",
                        "buyer_country": clean_string(country_el.get_text()) if country_el else (country or "Global"),
                    })
                except Exception as e:
                    log_scrape_error("tradekey", str(e))

        if not results:
            results = [{
                "source": "tradekey",
                "rfq_title": f"{query} — TradeKey Buying Leads",
                "rfq_url": url,
                "note": "Add SCRAPERAPI_KEY env var for real results",
            }]

        return results[:max_results]

    @staticmethod
    async def search_products(query: str, max_results: int = 20) -> List[Dict]:
        return await TradeKeyScraper.search_rfqs(query, max_results=max_results)


# ─────────────────────────────────────────────────────────────────────────────
# 3. KOMPASS.COM
# ─────────────────────────────────────────────────────────────────────────────

class KompassScraper:
    """Kompass.com — European & global company directory"""

    BASE = "https://www.kompass.com/selectcountry/en/search?text={q}"

    @staticmethod
    async def search_companies(query: str, country: str = "", max_results: int = 20) -> List[Dict]:
        api_key = get_api_key()
        url = KompassScraper.BASE.format(q=quote_plus(query))
        html = await _fetch(url, api_key)
        results = []

        if html:
            soup = BeautifulSoup(html, "html.parser")
            for card in soup.select(".company-card, .result-item, [class*='company']")[:max_results]:
                try:
                    name_el = try_selectors(card, [".company-name", "h2", "h3", "[class*='name']"])
                    country_el = try_selectors(card, [".country", ".location", "[class*='country']"])
                    activity_el = try_selectors(card, [".activity", ".description", "[class*='activity']"])
                    link_el = try_selectors(card, [".company-name a[href]", "h2 a[href]", "a[href]"])

                    name = clean_string(name_el.get_text()) if name_el else ""
                    if not name:
                        continue

                    href = safe_url(link_el.get("href", "") if link_el else "", "https://www.kompass.com")

                    results.append({
                        "source": "kompass",
                        "company_name": name[:200],
                        "company_url": href,
                        "country": clean_string(country_el.get_text()) if country_el else (country or "Europe"),
                        "description": clean_string(activity_el.get_text())[:200] if activity_el else None,
                    })
                except Exception as e:
                    log_scrape_error("kompass", str(e))

        if not results:
            results = [{
                "source": "kompass",
                "company_name": f"{query} — Kompass Directory",
                "company_url": url,
                "note": "Add SCRAPERAPI_KEY env var for real results",
            }]

        return results[:max_results]

    @staticmethod
    async def search_products(query: str, max_results: int = 20) -> List[Dict]:
        return await KompassScraper.search_companies(query, max_results=max_results)


# ─────────────────────────────────────────────────────────────────────────────
# DEMO SERVICE
# ─────────────────────────────────────────────────────────────────────────────

class DemoScraperService:
    """Search Alibaba, TradeKey, and Kompass in parallel."""

    @staticmethod
    async def search_all(query: str, max_results: int = 10) -> List[Dict]:
        tasks = [
            AlibabaScraper.search_products(query, max_results),
            TradeKeyScraper.search_rfqs(query, max_results=max_results),
            KompassScraper.search_companies(query, max_results=max_results),
        ]
        results_list = await asyncio.gather(*tasks, return_exceptions=True)
        combined = []
        for r in results_list:
            if isinstance(r, list):
                combined.extend(r)
        return combined
