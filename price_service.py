"""Gold price fetching from GoodReturns.in - Indian cities, per gram."""
import asyncio
import re
from datetime import datetime
import cloudscraper
from bs4 import BeautifulSoup


class GoodReturnsProvider:
    """Scrapes GoodReturns.in for city-specific Indian gold rates."""

    CITY_SLUGS = {
        'chennai': 'chennai',
        'bangalore': 'bangalore',
        'bengaluru': 'bangalore',
        'coimbatore': 'coimbatore',
        'pondicherry': 'pondicherry',
        'puducherry': 'pondicherry',
        'mumbai': 'mumbai',
        'delhi': 'delhi',
        'hyderabad': 'hyderabad',
        'kolkata': 'kolkata',
        'pune': 'pune',
        'kerala': 'kerala',
    }

    def __init__(self):
        self.scraper = cloudscraper.create_scraper(
            browser={'browser': 'chrome', 'platform': 'windows', 'desktop': True}
        )
        self.base_url = "https://www.goodreturns.in/gold-rates/"

    async def fetch_city(self, city: str) -> dict:
        city_slug = self.CITY_SLUGS.get(city.lower())
        if not city_slug:
            return {'success': False, 'error': f'Unknown city: {city}'}

        url = f"{self.base_url}{city_slug}.html"
        try:
            loop = asyncio.get_event_loop()
            data = await asyncio.wait_for(
                loop.run_in_executor(None, self._sync_fetch_city, url, city),
                timeout=30
            )
            return data
        except asyncio.TimeoutError:
            return {'success': False, 'error': 'GoodReturns: Timeout'}
        except Exception as e:
            return {'success': False, 'error': f'GoodReturns: {e}'}

    def _sync_fetch_city(self, url: str, city: str) -> dict:
        resp = self.scraper.get(url, timeout=20)
        if resp.status_code != 200:
            return {'success': False, 'error': f'HTTP {resp.status_code}'}

        soup = BeautifulSoup(resp.text, 'html.parser')
        rates = self._parse_gram_table(soup)

        if not rates.get('24k') or not rates.get('22k'):
            return {'success': False, 'error': 'Could not parse rates from page'}

        return {
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'city': city.title(),
            'price_24k': round(rates['24k'], 2),
            'price_22k': round(rates['22k'], 2),
            'change_pct_24k': rates.get('change_24k', 0),
            'change_pct_22k': rates.get('change_22k', 0),
            'source': f'goodreturns.in/{city.lower()}',
        }

    def _parse_gram_table(self, soup) -> dict:
        rates = {}
        tables = soup.find_all('table')

        for table in tables:
            rows = table.find_all('tr')
            if not rows:
                continue

            header_cells = [c.get_text(strip=True).lower() for c in rows[0].find_all(['td', 'th'])]

            if not any('24' in cell for cell in header_cells):
                continue

            target_row = None
            for row in rows[1:]:
                cells = [c.get_text(strip=True) for c in row.find_all(['td', 'th'])]
                if cells and cells[0] == '1':
                    target_row = cells
                    break

            if not target_row:
                continue

            # Map header positions to extract prices
            col_24k = None
            col_22k = None
            for col_idx, header in enumerate(header_cells):
                if '24' in header and col_24k is None:
                    col_24k = col_idx
                elif '22' in header and col_22k is None:
                    col_22k = col_idx

            # Extract 24K price and change
            if col_24k is not None and col_24k < len(target_row):
                price = self._extract_price(target_row[col_24k])
                if price and 1000 < price < 50000:
                    rates['24k'] = price
                    change = self._extract_change(target_row[col_24k])
                    if change is not None:
                        rates['change_24k'] = change

            # Extract 22K price and change
            if col_22k is not None and col_22k < len(target_row):
                price = self._extract_price(target_row[col_22k])
                if price and 1000 < price < 50000:
                    rates['22k'] = price
                    change = self._extract_change(target_row[col_22k])
                    if change is not None:
                        rates['change_22k'] = change

            if rates.get('24k') and rates.get('22k'):
                break

        return rates

    def _extract_price(self, text: str) -> float:
        if not text:
            return 0
        cleaned = re.sub(r'\([^)]*\)', '', text)
        cleaned = cleaned.replace('?', '').replace('Rs.', '').replace('Rs', '').strip()
        match = re.search(r'(\d{1,3}(?:,\d{3})*(?:\.\d+)?|\d+(?:\.\d+)?)', cleaned)
        if match:
            try:
                val = float(match.group(1).replace(',', ''))
                return val
            except ValueError:
                pass
        return 0

    def _extract_change(self, text: str) -> float:
        match = re.search(r'\(([-+]?\d+)\)', text)
        if match:
            try:
                return float(match.group(1))
            except ValueError:
                pass
        return 0

    async def fetch_all_cities(self, cities: list) -> list:
        tasks = [self.fetch_city(city) for city in cities]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        return [
            r for r in results
            if isinstance(r, dict) and r.get('success')
        ]


class GoldPriceService:
    def __init__(self):
        self.provider = GoodReturnsProvider()
        self.default_cities = ['chennai', 'bangalore', 'coimbatore', 'pondicherry']

    async def get_current_price(self, city: str = 'chennai') -> dict:
        result = await self.provider.fetch_city(city)
        if result.get('success'):
            return result
        if city.lower() != 'chennai':
            return await self.provider.fetch_city('chennai')
        return result

    async def get_all_city_prices(self) -> list:
        return await self.provider.fetch_all_cities(self.default_cities)


price_service = GoldPriceService()
