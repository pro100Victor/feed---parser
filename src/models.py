from typing import Optional

from pydantic import BaseModel, ConfigDict


class Offer(BaseModel):
    """Единый внутренний формат (DTO) одного туристического предложения."""

    model_config = ConfigDict(extra="forbid")

    source: str
    operator: str
    offer_id: str
    hotel_code: str
    hotel_name: str
    stars: int
    country: str
    region: str
    checkin: str
    nights: int
    board: str
    adults: int
    children: int
    price: float
    currency: str


class ProcessResult(BaseModel):
    """Ответ API после обработки файла."""

    filename: str
    total_read: int
    valid_count: int
    rejected_count: int
    duplicate_count: int
    success_rate: str
    status: str
    valid_file: str
    rejected_file: str
    summary_file: str
    timestamp: str


class UploadResponse(BaseModel):
    """Ответ API после загрузки файла."""

    message: str
    file_id: str
    filename: str
    file_size: int
    status: str
    result: Optional[ProcessResult] = None
