from fastapi import FastAPI, HTTPException, Query
from typing import List 
import uvicorn
import os
from datetime import datetime

from models import ParsedTenderInfo, Tender, Info
from rostender_parser import RostenderParser
from csv_storage import CSVStorage

app = FastAPI(
    title="Tender Parser API",
    description="API для получения данных о тендерах с сайта b2b-center.ru",
    version="1.0.0",
)


@app.get("/")
async def root() -> Info:
    return Info(
        message="Tender Parser API",
        version="1.0.0",
        endpoints={
            "tenders": "/tenders - получение списка тендеров",
            "parse": "/parse - парсинг новых тендеров",
            "docs": "/docs - документация API",
        },
    )


@app.get("/tenders", response_model=List[Tender])
async def get_tenders(
    limit: int = Query(
        default=10, ge=1, le=1000, description="Количество тендеров для возврата"
    ),
    offset: int = Query(default=0, ge=0, description="Смещение для пагинации")
) -> list[Tender]:

    csv_file = "tenders.csv"
    tenders = []

    if not tenders and os.path.exists(csv_file):
        try:
            storage = CSVStorage(csv_file)
            tenders = storage.load_tenders(limit=limit, offset=offset)

        except Exception as e:
            print(f"Ошибка при загрузке из CSV: {e}")

    if not tenders:
        raise HTTPException(
            status_code=404,
            detail="Тендеры не найдены. Возможно, нужно сначала запустить парсинг.",
        )

    return tenders[offset:offset+limit]


@app.post("/parse")
async def parse_tenders(
    max_count: int = Query(
        default=10,
        ge=1,
        le=1000,
        description="Максимальное количество тендеров для парсинга",
    ),
    save_to_csv: bool = Query(default=True, description="Сохранить в csv файл"),
) -> ParsedTenderInfo:
    try:
        tenders = await RostenderParser().async_parse_tenders(max_count)

        if not tenders:
            raise HTTPException(status_code=404, detail="Не удалось найти тендеры")

        if save_to_csv:
            storage = CSVStorage("tenders.csv")
            storage.save_tenders(tenders)

        return ParsedTenderInfo(
            message=f"Успешно спарсено {len(tenders)} тендеров",
            count=len(tenders),
            saved_to_db=save_to_csv,
            tenders=tenders[:5]
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка при парсинге: {str(e)}")


@app.get("/health")
async def health_check():
    """Проверка работоспособности API"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


if __name__ == "__main__":
    uvicorn.run("api:app", host="0.0.0.0", port=8000, log_level="info", reload=True)
