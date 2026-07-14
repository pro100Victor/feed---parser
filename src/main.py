import json
import shutil
import uuid
from datetime import datetime
from pathlib import Path
from typing import List

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse

from .duplicate_checker import find_duplicates
from .models import Offer, ProcessResult, UploadResponse
from .normalizer import normalize
from .parser import parse_file
from .report_writer import (
    write_rejected_offers,
    write_summary,
    write_valid_offers,
)
from .validator import validate_offer


BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE_DIR / "uploads"
OUTPUT_DIR = BASE_DIR / "output"
ALLOWED_EXTENSIONS = {".csv", ".xml"}

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(
    title="Feed Parser API",
    description="Парсер и нормализация фидов туроператоров",
    version="1.1.0",
)


def validate_file_id(file_id: str) -> str:
    """Проверяет UUID и возвращает его в едином формате."""

    try:
        return str(uuid.UUID(file_id))
    except (TypeError, ValueError, AttributeError):
        raise HTTPException(status_code=400, detail="Некорректный file_id")


@app.get("/")
async def root():
    """Возвращает сведения о сервисе и список основных адресов API."""

    return {
        "service": "Feed Parser API",
        "version": "1.1.0",
        "endpoints": {
            "/": "Информация о сервисе",
            "/health": "Проверка состояния",
            "/upload": "Загрузить файл (POST)",
            "/process/{file_id}": "Обработать файл (POST)",
            "/result/{file_id}": "Получить итог (GET)",
            "/download/{file_type}/{file_id}": "Скачать отчет (GET)",
            "/file/{file_id}": "Удалить файл и отчеты (DELETE)",
            "/docs": "Swagger-документация",
        },
    }


@app.get("/health")
async def health():
    """Проверяет, что сервер и рабочие папки доступны."""

    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "uploads_dir": UPLOAD_DIR.exists(),
        "output_dir": OUTPUT_DIR.exists(),
    }


@app.post("/upload", response_model=UploadResponse)
async def upload_file(file: UploadFile = File(...)):
    """Проверяет формат и сохраняет один CSV- или XML-файл."""

    original_filename = Path((file.filename or "").replace("\\", "/")).name
    extension = Path(original_filename).suffix.lower()

    if not original_filename or extension not in ALLOWED_EXTENSIONS:
        allowed = ", ".join(sorted(ALLOWED_EXTENSIONS))
        raise HTTPException(
            status_code=400,
            detail=f"Неподдерживаемый формат. Разрешены: {allowed}",
        )

    file_id = str(uuid.uuid4())
    file_path = UPLOAD_DIR / f"{file_id}_{original_filename}"

    try:
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as error:
        file_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка сохранения файла: {error}",
        )

    return UploadResponse(
        message="Файл успешно загружен",
        file_id=file_id,
        filename=original_filename,
        file_size=file_path.stat().st_size,
        status="uploaded",
        result=None,
    )


@app.post("/process/{file_id}", response_model=ProcessResult)
async def process_file(file_id: str):
    """Запускает всю цепочку обработки и формирует три отчета."""

    file_id = validate_file_id(file_id)
    uploaded_files = sorted(UPLOAD_DIR.glob(f"{file_id}_*"))

    if not uploaded_files:
        raise HTTPException(
            status_code=404,
            detail=f"Файл с ID {file_id} не найден",
        )

    file_path = uploaded_files[0]
    original_filename = file_path.name.removeprefix(f"{file_id}_")

    try:
        raw_offers = parse_file(file_path)
        total_read = len(raw_offers)

        if total_read == 0:
            raise HTTPException(
                status_code=400,
                detail="Файл пуст или не содержит данных",
            )

        normalized_offers = normalize(raw_offers)
        valid_offers: List[Offer] = []
        rejected_offers = []

        for offer_data in normalized_offers:
            offer_dto, errors = validate_offer(offer_data)

            if offer_dto is not None:
                valid_offers.append(offer_dto)
            else:
                rejected_offer = offer_data.copy()
                rejected_offer["_errors"] = "; ".join(errors)
                rejected_offers.append(rejected_offer)

        unique_offers, duplicates = find_duplicates(valid_offers)

        for duplicate in duplicates:
            reason = duplicate.pop("_duplicate_reason", "Дубликат")
            duplicate["_errors"] = reason
            rejected_offers.append(duplicate)

        base_name = f"{file_id}_{Path(original_filename).stem}"
        valid_path = write_valid_offers(
            unique_offers,
            str(OUTPUT_DIR),
            base_name,
        )
        rejected_path = write_rejected_offers(
            rejected_offers,
            str(OUTPUT_DIR),
            base_name,
        )

        sources = {
            "csv": sum(1 for offer in raw_offers if offer.get("source") == "csv"),
            "xml": sum(1 for offer in raw_offers if offer.get("source") == "xml"),
        }
        summary_path = write_summary(
            file_id=file_id,
            total_read=total_read,
            valid_count=len(unique_offers),
            rejected_count=len(rejected_offers),
            duplicate_count=len(duplicates),
            sources=sources,
            output_dir=str(OUTPUT_DIR),
            base_name=base_name,
        )

        success_rate = f"{(len(unique_offers) / total_read * 100):.1f}%"
        return ProcessResult(
            filename=original_filename,
            total_read=total_read,
            valid_count=len(unique_offers),
            rejected_count=len(rejected_offers),
            duplicate_count=len(duplicates),
            success_rate=success_rate,
            status="OK" if len(unique_offers) == total_read else "Есть ошибки",
            valid_file=valid_path.name,
            rejected_file=rejected_path.name,
            summary_file=summary_path.name,
            timestamp=datetime.now().isoformat(),
        )
    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка обработки: {error}",
        )


@app.get("/result/{file_id}")
async def get_result(file_id: str):
    """Возвращает summary для уже обработанного файла."""

    file_id = validate_file_id(file_id)
    summary_files = sorted(OUTPUT_DIR.glob(f"summary_{file_id}_*.json"))

    if not summary_files:
        raise HTTPException(
            status_code=404,
            detail=f"Результаты для файла {file_id} не найдены",
        )

    with summary_files[0].open("r", encoding="utf-8") as file:
        return json.load(file)


@app.get("/download/{file_type}/{file_id}")
async def download_file(file_type: str, file_id: str):
    """Отдает один из отчетов: valid, rejected или summary."""

    file_id = validate_file_id(file_id)
    patterns = {
        "valid": f"valid_offers_{file_id}_*.json",
        "rejected": f"rejected_offers_{file_id}_*.csv",
        "summary": f"summary_{file_id}_*.json",
    }

    if file_type not in patterns:
        raise HTTPException(
            status_code=400,
            detail="file_type должен быть valid, rejected или summary",
        )

    files = sorted(OUTPUT_DIR.glob(patterns[file_type]))
    if not files:
        raise HTTPException(
            status_code=404,
            detail=f"Файл типа {file_type} для ID {file_id} не найден",
        )

    return FileResponse(files[0], filename=files[0].name)


@app.delete("/file/{file_id}")
async def delete_file(file_id: str):
    """Удаляет загруженный файл и все связанные отчеты."""

    file_id = validate_file_id(file_id)
    deleted_files = []
    related_files = list(UPLOAD_DIR.glob(f"{file_id}_*"))
    related_files += list(OUTPUT_DIR.glob(f"*_{file_id}_*"))

    for file_path in related_files:
        file_path.unlink()
        deleted_files.append(str(file_path))

    return {
        "message": f"Удалено {len(deleted_files)} файлов",
        "deleted_files": deleted_files,
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("src.main:app", host="0.0.0.0", port=8000, reload=True)
