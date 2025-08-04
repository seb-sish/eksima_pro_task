import aiohttp
import asyncio
from bs4 import BeautifulSoup
from typing import List, Optional
from datetime import datetime

from models.tender import Tender


class RostenderParser():
    def __init__(self):
        self.base_url = "https://rostender.info/"
        self.market_url = f"{self.base_url}/extsearch/"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }

    def parse_tenders(self, max_count: int = 100) -> List[Tender]:
        return asyncio.run(self.async_parse_tenders(max_count))
    
    async def async_parse_tenders(self, max_count: int = 100) -> List[Tender]:
        tenders = []
        page = 1

        async with aiohttp.ClientSession(headers=self.headers) as session:
            while len(tenders) < max_count:
                try:
                    print(f"Парсинг страницы {page}...")

                    # Получаем страницу с тендерами
                    url = f"{self.market_url}?page={page}"
                    async with session.get(
                        url, timeout=aiohttp.ClientTimeout(total=10)
                    ) as response:
                        response.raise_for_status()
                        content = await response.text()

                    soup = BeautifulSoup(content, "lxml")

                    # Ищем блоки с тендерами
                    tender_articles = soup.find_all("article", class_="tender-row")

                    if not tender_articles:
                        print("Тендеры не найдены на странице")
                        break

                    for tender in tender_articles:
                        if len(tenders) >= max_count:
                            break

                        tender = self._parse_tender_block(tender)
                        if tender:
                            tenders.append(tender)

                    page += 1
                    await asyncio.sleep(1) 

                except Exception as e:
                    print(f"Ошибка при парсинге страницы {page}: {e}")
                    break

        return tenders[:max_count]

    def _parse_tender_block(self, block) -> Optional[Tender]:
        try:
            # Номер тендера
            number_elem = block.find("span", class_="tender__number")
            number = number_elem.text.strip().split()[-1] if number_elem else "N/A"

            # Описание и ссылка
            desc_elem = block.find("a", class_="tender-info__description")
            description = desc_elem.text.strip() if desc_elem else "N/A"
            url = (
                self.base_url + desc_elem["href"]
                if desc_elem and desc_elem.get("href")
                else ""
            )

            # Отрасли
            industries_elem = block.find_all("a", class_="list-branches__link")
            industries = [elem.text.strip() for elem in industries_elem] if industries_elem else []

            # Цена
            price_elem = block.find("div", class_="starting-price__price")
            price_text = price_elem.text.strip() if price_elem else ""
            start_price = self._extract_price(price_text)

            # Дата окончания
            date_elem = block.find("span", class_="tender__countdown-text")
            end_time = (
                block.find("span", class_="tender__countdown-container").text.strip()
                if block.find("span", class_="tender__countdown-container")
                else None
            )
        
            end_date = (
                self._parse_date(date_elem.find("span", class_="black").text.strip(), end_time) 
                if date_elem 
                else None
            )

            return Tender(
                number=number,
                description=description,
                url=url,
                industries=industries,
                end_date=end_date,
                start_price=start_price,
            )

        except Exception as e:
            print(f"Ошибка при парсинге блока тендера: {e}")
            return None

    def _extract_price(self, price_text: str) -> Optional[float]:
        try:
            import re
            price_clean = re.sub(r"[^\d.,]", "", price_text)
            price_clean = price_clean.replace(",", ".")
            return float(price_clean) if price_clean else None
        except Exception:
            return None

    def _parse_date(self, date_text: str, time_text: Optional[str]) -> Optional[datetime]:
        try:
            import re
            
            date_match = re.search(r"(\d{1,2})\.(\d{1,2})\.(\d{4})", date_text)
            if date_match:
                day, month, year = date_match.groups()
                if time_text:
                    time_match = re.search(r"(\d{1,2}):(\d{2})", time_text)
                    if time_match:
                        hour, minute = time_match.groups()
                        return datetime(int(year), int(month), int(day), int(hour), int(minute))
                    else:
                        return datetime(int(year), int(month), int(day))
        except Exception:
            pass
        return None
