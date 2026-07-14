import csv
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Union

from .models import Offer


OfferRecord = Union[Offer, Dict[str, Any]]


def _build_path(
    output_dir: str,
    prefix: str,
    extension: str,
    base_name: str,
) -> Path:
    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)
    filename = f"{prefix}_{base_name}.{extension}" if base_name else f"{prefix}.{extension}"
    return directory / filename


def _to_dict(offer: OfferRecord) -> Dict[str, Any]:
    if isinstance(offer, Offer):
        return offer.model_dump()
    return dict(offer)


def write_valid_offers(
    offers: List[Offer],
    output_dir: str = "output",
    base_name: str = "",
) -> Path:
    """Сохраняет валидные DTO Offer в JSON."""

    file_path = _build_path(output_dir, "valid_offers", "json", base_name)
    data = [_to_dict(offer) for offer in offers]

    with file_path.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)

    print(f"Валидные записи сохранены: {file_path}")
    return file_path


def write_rejected_offers(
    rejected: List[Dict[str, Any]],
    output_dir: str = "output",
    base_name: str = "",
) -> Path:
    """Сохраняет отклоненные предложения и причины в CSV."""

    file_path = _build_path(output_dir, "rejected_offers", "csv", base_name)

    with file_path.open("w", encoding="utf-8", newline="") as file:
        if rejected:
            fieldnames = []
            for offer in rejected:
                for field in offer:
                    if field not in fieldnames:
                        fieldnames.append(field)

            writer = csv.DictWriter(file, fieldnames=fieldnames, delimiter=";")
            writer.writeheader()
            writer.writerows(rejected)
        else:
            writer = csv.writer(file, delimiter=";")
            writer.writerow(["message"])
            writer.writerow(["Все записи валидны"])

    print(f"Отклоненные записи сохранены: {file_path}")
    return file_path


def write_summary(
    file_id: str,
    total_read: int,
    valid_count: int,
    rejected_count: int,
    duplicate_count: int,
    sources: Dict[str, int],
    output_dir: str = "output",
    base_name: str = "",
) -> Path:
    """Сохраняет краткую статистику, не перезаписывая отчеты других файлов."""

    file_path = _build_path(output_dir, "summary", "json", base_name)
    summary = {
        "file_id": file_id,
        "timestamp": datetime.now().isoformat(),
        "total_read": total_read,
        "valid_count": valid_count,
        "rejected_count": rejected_count,
        "duplicate_count": duplicate_count,
        "sources": sources,
        "summary": {
            "success_rate": (
                f"{(valid_count / total_read * 100):.1f}%"
                if total_read > 0
                else "0%"
            ),
            "status": "OK" if valid_count == total_read else "Есть ошибки",
        },
    }

    with file_path.open("w", encoding="utf-8") as file:
        json.dump(summary, file, ensure_ascii=False, indent=2)

    print(f"Итоговый отчет: {file_path}")
    return file_path
