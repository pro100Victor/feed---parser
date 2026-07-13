import os
import uuid
import shutil
import glob
from typing import List

from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse, FileResponse
from datetime import datetime

# Импортируем наши модули
from .models import ProcessResult, ErrorResponse, UploadResponse
from .parser import parse_file
from .normalizer import normalize
from .validator import validate_offer
from .duplicate_checker import find_duplicates
from .report_writer import write_valid_offers, write_rejected_offers, write_summary

# FastAPI() - создает экземпляр приложения
app = FastAPI(
    title="Feed Parser API",
    description="Парсер и нормализация фидов туроператоров",
    version="1.0.0"
)

# Создаем папки, если их нет
os.makedirs("uploads", exist_ok=True)
os.makedirs("output", exist_ok=True)

# Разрешенные расширения
allowed_extensions = {'.csv', '.xml'}


@app.get("/")
async def root():
    """Корневой эндпоинт. Возвращает информацию о сервисе и список доступных эндпоинтов"""
    return {
        "service": "Feed Parser API",
        "version": "1.0.0",
        "endpoints": {
            "/": "Информация о сервисе",
            "/health": "Проверка здоровья",
            "/upload": "Загрузить файл (POST)",
            "/process/{file_id}": "Обработать загруженный файл (POST)",
            "/result/{file_id}": "Получить результат обработки (GET)",
            "/download/{file_type}/{file_id}": "Скачать отчет (GET)",
            "/docs": "Swagger документация"
        }
    }


@app.get("/health")
async def health():
    """
    Проверка здоровья сервиса. Используется для мониторинга, проверяет:
    - Статус сервера
    - Наличие папок uploads и output
    - Текущее время
    """
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "uploads_dir": os.path.exists("uploads"),
        "output_dir": os.path.exists("output")
    }


@app.post("/upload", response_model=UploadResponse)
async def upload_file(file: UploadFile = File(...)):
    """Загрузить файл для обработки"""
    extension = os.path.splitext(file.filename)[1].lower()

    if extension not in allowed_extensions:
        # HTTPException - ошибка HTTP с кодом 400 (Bad Request)
        raise HTTPException(
            status_code=400,
            detail=f"Неподдерживаемый формат. Разрешены: {', '.join(allowed_extensions)}"
        )

    # Генерируем уникальный ID
    # uuid.uuid4() - создает случайный уникальный идентификатор
    file_id = str(uuid.uuid4())

    # Сохраняем файл с уникальным именем
    file_path = f"uploads/{file_id}_{file.filename}"

    try:
        # Открываем файл для записи в бинарном режиме
        with open(file_path, "wb") as buffer:
            # shutil.copyfileobj() - копирует содержимое файла
            # file.file - объект загруженного файла
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка сохранения файла: {e}"
        )

    # Получаем размер файла
    file_size = os.path.getsize(file_path)

    # Возвращаем ответ
    return UploadResponse(
        message="Файл успешно загружен",
        file_id = file_id,
        filename=file.filename,
        file_size=file_size,
        status="uploaded",
        result=None
    )


@app.post("/process/{file_id}")
async def process_file(file_id: str):
    """
    Обработать загруженный файл

    Шаги обработки:
    1. Найти файл по ID
    2. Распарсить (CSV или XML)
    3. Нормализовать данные
    4. Проверить качество (валидация)
    5. Удалить дубликаты
    6. Создать отчеты
    7. Вернуть результат
    """
    # Ищем файл в папке uploads
    # glob.glob() - ищет файлы по шаблону
    files = glob.glob(f"uploads/{file_id}_*")

    if not files:
        raise HTTPException(
            status_code=404,
            detail=f"Файл с ID {file_id} не найден"
        )

    file_path = files[0]
    filename = os.path.basename(file_path)

    try:
        # 1. Парсим файл
        # parse_file() - функция из parser.py
        raw_offers = parse_file(file_path)
        total_read = len(raw_offers)

        if total_read == 0:
            raise HTTPException(
                status_code=400,
                detail="Файл пуст или не содержит данных"
            )

        # 2. Нормализуем
        # normalize() - из normalizer.py
        normalized_offers = normalize(raw_offers)

        # 3. Валидируем
        valid_offers = []
        rejected_offers = []

        for offer in normalized_offers:
            # validate_offer() - из validator.py
            is_valid, errors = validate_offer(offer)

            if is_valid:
                valid_offers.append(offer)
            else:
                # Добавляем ошибки в запись
                offer_copy = offer.copy()
                offer_copy['_errors'] = '; '.join(errors)
                rejected_offers.append(offer_copy)

        # 4. Убираем дубли
        # find_duplicates() - из duplicate_checker.py
        unique_offers, duplicates = find_duplicates(valid_offers)

        # Добавляем дубликаты в отклоненные
        for dup in duplicates:
            dup_copy = dup.copy()
            reason = dup_copy.pop('_duplicate_reason', 'Дубликат')
            dup_copy['_errors'] = reason
            rejected_offers.append(dup_copy)

        # 5. Сохраняем отчеты
        # Используем file_id как базовое имя
        base_name = f"{file_id}_{os.path.splitext(filename)[0]}"

        write_valid_offers(unique_offers, "output", base_name)
        write_rejected_offers(rejected_offers, "output", base_name)

        # Статистика по источникам
        sources = {
            "csv": sum(1 for o in raw_offers if o.get('source') == 'csv'),
            "xml": sum(1 for o in raw_offers if o.get('source') == 'xml')
        }

        write_summary(
            file_id=file_id,
            total_read=total_read,
            valid_count=len(unique_offers),
            rejected_count=len(rejected_offers),
            duplicate_count=len(duplicates),
            sources=sources,
            output_dir="output",
            base_name=base_name
        )

        # Формируем результат
        result = ProcessResult(
            filename=filename,
            total_read=total_read,
            valid_count=len(unique_offers),
            rejected_count=len(rejected_offers),
            duplicate_count=len(duplicates),
            success_rate=f"{(len(unique_offers) / total_read * 100):.1f}%" if total_read > 0 else "0%",
            status="OK" if len(unique_offers) == total_read else "Есть ошибки",
            valid_file=f"valid_offers_{base_name}.json",
            rejected_file=f"rejected_offers_{base_name}.csv",
            summary_file=f"summary_{base_name}.json",
            timestamp=datetime.now().isoformat()
        )

        return result

    except HTTPException:
        # Перевыбрасываем HTTP ошибки
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка обработки: {str(e)}"
        )


@app.get("/result/{file_id}")
async def get_result(file_id: str):
    """Получить результат обработки файла"""
    # Ищем summary файл
    summary_files = glob.glob(f"output/summary_{file_id}_*.json")

    if not summary_files:
        raise HTTPException(
            status_code=404,
            detail=f"Результаты для файла {file_id} не найдены"
        )

    # Читаем и возвращаем содержимое
    with open(summary_files[0], 'r', encoding='utf-8') as f:
        import json
        data = json.load(f)

    return data


@app.get("/download/{file_type}/{file_id}")
async def download_file(file_type: str, file_id: str):
    """
    Скачать отчет

    Типы файлов:
    - valid: валидные записи (JSON)
    - rejected: отклоненные записи (CSV)
    - summary: статистика (JSON)
    """
    # Определяем шаблон поиска
    if file_type == 'summary':
        pattern = f"output/summary_{file_id}_*.json"
    else:
        pattern = f"output/{file_type}_offers_{file_id}_*.{'json' if file_type == 'valid' else 'csv'}"

    # Ищем файлы
    files = glob.glob(pattern)

    if not files:
        raise HTTPException(
            status_code=404,
            detail=f"Файл типа {file_type} для ID {file_id} не найден"
        )

    # Возвращаем файл
    return FileResponse(
        files[0],
        filename=os.path.basename(files[0])
    )


@app.delete("/file/{file_id}")
async def delete_file(file_id: str):
    """Удалить файл и все связанные с ним отчеты"""
    deleted_files = []

    # Удаляем загруженный файл
    uploaded = glob.glob(f"uploads/{file_id}_*")
    for f in uploaded:
        os.remove(f)
        deleted_files.append(f)

    # Удаляем отчеты
    reports = glob.glob(f"output/*_{file_id}_*")
    for f in reports:
        os.remove(f)
        deleted_files.append(f)

    return {
        "message": f"Удалено {len(deleted_files)} файлов",
        "deleted_files": deleted_files
    }


if __name__ == "__main__":
    import uvicorn

    # uvicorn.run() - запускает ASGI сервер
    # host="0.0.0.0" - слушаем все интерфейсы
    # port=8000 - порт
    # reload=True - автоматическая перезагрузка при изменениях
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)