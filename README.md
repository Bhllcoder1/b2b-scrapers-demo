# B2B Scrapers Demo

Async Python scrapers for 3 major B2B trade platforms:

| Platform | Type | Coverage |
|----------|------|----------|
| [Alibaba.com](https://alibaba.com) | Product listings | China / Global |
| [TradeKey.com](https://tradekey.com) | Buying leads (RFQ) | Global |
| [Kompass.com](https://kompass.com) | Company directory | Europe / Global |

## Installation

```bash
pip install git+https://github.com/Bhllcoder1/b2b-scrapers-demo.git
```

Or clone and install:

```bash
git clone https://github.com/Bhllcoder1/b2b-scrapers-demo.git
cd b2b-scrapers-demo
pip install -e .
```

## Quick Start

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

## Individual Scrapers

```python
from b2b_scrapers import AlibabaScraper, TradeKeyScraper, KompassScraper

# Alibaba product search
results = await AlibabaScraper.search_products("cotton fabric", max_results=20)

# TradeKey buying leads
leads = await TradeKeyScraper.search_rfqs("leather goods", country="Turkey")

# Kompass company directory
companies = await KompassScraper.search_companies("textile exporter", country="Italy")
```

## Environment Variables

| Variable | Description |
|----------|-------------|
| `SCRAPERAPI_KEY` | [ScraperAPI](https://scraperapi.com) key — enables HTML parsing. Without it, direct search URLs are returned as fallback. |

## Requirements

- Python 3.10+
- httpx, beautifulsoup4, lxml
