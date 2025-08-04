from pydantic import BaseModel

class Info(BaseModel):
    """Информация о тендерах и API"""
    message: str
    version: str
    endpoints: dict[str, str]
