# 🕷️ B2B Scrapers Demo

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![httpx](https://img.shields.io/badge/httpx-async-000000)
![BeautifulSoup](https://img.shields.io/badge/BeautifulSoup-lxml-43B02A)

Async Python scrapers for 3 major B2B trade platforms:

| Platform | Type | Coverage |
|----------|------|----------|
| [Alibaba.com](https://alibaba.com) | Product listings | China / Global |
| [TradeKey.com](https://tradekey.com) | Buying leads (RFQ) | Global |
| [Kompass.com](https://kompass.com) | Company directory | Europe / Global |

Built with `httpx` + `asyncio` for concurrent fetching and `BeautifulSoup`/`lxml` for HTML parsing. Each scraper tries a list of CSS selectors in order (site markup changes over time) and falls back to returning a direct search URL if parsing yields nothing, so calls never hard-fail.

## ⚙️ Installation

```bash
pip install git+https://github.com/Bhllcoder1/b2b-scrapers-demo.git
```

Or clone and install:

```bash
git clone https://github.com/Bhllcoder1/b2b-scrapers-demo.git
cd b2b-scrapers-demo
pip install -e .
```

## 🚀 Quick Start

```python
import asyncio
from b2b_scrapers import DemoScraperService

async def main():
    results = await DemoScraperService.search_all("textile manufacturer", max_results=10)
    for r in results:
        print(r["source"], r.get("product_name") or r.get("company_name") or r.get("rfq_title"))

asyncio.run(main())
```

Run the included example:

```bash
SCRAPERAPI_KEY=your_key python example.py
```

## 🔍 Individual Scrapers

```python
from b2b_scrapers import AlibabaScraper, TradeKeyScraper, KompassScraper

# Alibaba product search
results = await AlibabaScraper.search_products("cotton fabric", max_results=20)

# TradeKey buying leads
leads = await TradeKeyScraper.search_rfqs("leather goods", country="Turkey")

# Kompass company directory
companies = await KompassScraper.search_companies("textile exporter", country="Italy")
```

`DemoScraperService.search_all()` runs all three scrapers concurrently via `asyncio.gather` and returns the combined list.

## ⚡ How It Works

- **Fetching** — `retry_fetch()` in `base_scraper.py` retries failed requests up to 3 times with exponential backoff (1s / 2s / 4s), and backs off 60s on HTTP 429 before retrying.
- **Proxying (optional)** — if `SCRAPERAPI_KEY` is set, requests are routed through [ScraperAPI](https://scraperapi.com); otherwise `httpx` fetches pages directly.
- **Parsing** — each scraper tries several CSS selector candidates per field (`try_selectors()`) to tolerate markup drift, and sanitizes extracted text (`clean_string()`) and links (`safe_url()`, `normalize_url()`) before returning results.
- **No results** — if a page can't be fetched or parsed, the scraper returns a single fallback entry pointing at the direct search URL instead of raising.

## 🔑 Environment Variables

| Variable | Description |
|----------|-------------|
| `SCRAPERAPI_KEY` | [ScraperAPI](https://scraperapi.com) key — enables HTML parsing. Without it, direct search URLs are returned as fallback. |

## 📋 Requirements

- Python 3.10+
- httpx, beautifulsoup4, lxml

## ⚠️ Disclaimer

This is a demo/educational project illustrating async scraping patterns (retry logic, selector fallback chains, proxy integration). It is not affiliated with Alibaba, TradeKey, or Kompass. Scraping these sites may be subject to their respective Terms of Service — review each platform's ToS and `robots.txt` and obtain permission where required before using this against live pages, especially for production or commercial use.
