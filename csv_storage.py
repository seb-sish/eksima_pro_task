import csv
from typing import List
from models.tender import Tender


class CSVStorage:
    def __init__(self, filepath: str):
        self.filepath = filepath

    def save_tenders(self, tenders: List[Tender]) -> None:
        if not tenders:
            print("Нет тендеров для сохранения")
            return

        with open(self.filepath, "w", newline="", encoding="utf-8") as csvfile:
            fieldnames = [
                "number",
                "description",
                "url",
                "industries",
                "end_date",
                "start_price",
            ]

            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()

            for tender in tenders:
                row = tender.to_csv()
                writer.writerow(row)

        print(f"Сохранено {len(tenders)} тендеров в {self.filepath}")

    def load_tenders(self, limit: int = 10, offset: int = 0) -> List[Tender]:
        current, last = offset, offset + limit
        tenders = []

        try:
            with open(self.filepath, "r", encoding="utf-8") as csvfile:
                reader = csv.DictReader(csvfile)

                while current < last:
                    row = next(reader, None)
                    if row is None:
                        break

                    tender = Tender(
                        number=row["number"],
                        description=row["description"],
                        url=row["url"],
                        industries=row["industries"].split(" | ") if row["industries"] else [],
                        end_date=self._parse_date(row["end_date"]),
                        start_price=float(row["start_price"])
                        if row["start_price"]
                        else None,
                    )
                    tenders.append(tender)
                    current += 1

        except FileNotFoundError:
            print(f"Файл {self.filepath} не найден")
        except Exception as e:
            print(f"Ошибка при загрузке из CSV: {e}")

        return tenders

    def _parse_date(self, date_str: str):
        if not date_str or date_str == "None":
            return None

        try:
            from datetime import datetime

            return datetime.fromisoformat(date_str)
        except Exception:
            return None
