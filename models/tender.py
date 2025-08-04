from typing import Optional
from datetime import datetime

from pydantic import BaseModel


class Tender(BaseModel):
    number: str
    description: str
    url: str
    industries: list[str]
    end_date: Optional[datetime]
    start_price: Optional[float]

    def to_csv(self) -> dict:
        return {
            "number": self.number,
            "description": self.description,
            "url": self.url,
            "industries": " | ".join(self.industries) if self.industries else None,
            "end_date": self.end_date.isoformat() if self.end_date else None,
            "start_price": self.start_price
        }

class ParsedTenderInfo(BaseModel):
    message: str
    count: int
    saved_to_db: bool
    tenders: list[Tender]