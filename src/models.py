from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class Offer(BaseModel):
    source: str  # Откуда данные: "csv" или "xml"
    operator: str # Название оператора
    offer_id: str # Уникальный ID предложения
    hotel_code: str # Код отеля
    hotel_name: str # Название отеля
    stars: int  # Количество звезд (1-5)
    country: str  # Страна
    region: str # Регион/город
    checkin: str  # Дата заезда (YYYY-MM-DD)
    nights: int # Количество ночей
    board: str # Тип питания (AI, BB, HB, FB, RO, UAI, UALL)
    adults: int # Количество взрослых
    children: int # Количество детей
    price: float # Цена (может быть с копейками)
    currency: str  # Валюта (RUB, USD, EUR)

class ProcessResult(BaseModel):
    filename: str # Имя файла
    total_read: int # Всего записей прочитано
    valid_count: int # Валидных записей
    rejected_count: int # Отклоненных записей
    duplicate_count: int # Дубликатов найдено
    success_rate: str # Процент успеха
    status: str # Статус
    valid_file: str # Путь к файлу с валидными записями
    rejected_file: str # Путь к файлу с отклоненными
    summary_file: str # Путь к файлу со статистикой
    timestamp: str # Время обработки

class ErrorResponse(BaseModel):
    error: str # Краткое описание ошибки
    details: Optional[str] = None # Детали (опционально)

class UploadResponse(BaseModel):
    message: str # Сообщение пользователю
    filename: str  # Имя загруженного файла
    file_size: int # Размер файла в байтах
    status: str # Статус: "uploaded"
    result: Optional[ProcessResult] = None # Результат (если уже обработан)