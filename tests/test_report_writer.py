import csv
import json

from src.models import Offer
from src.report_writer import (
    write_rejected_offers,
    write_summary,
    write_valid_offers,
)


def test_summary_uses_base_name_and_does_not_overwrite(tmp_path):
    first = write_summary(
        "id-1", 1, 1, 0, 0, {"csv": 1, "xml": 0}, str(tmp_path), "first"
    )
    second = write_summary(
        "id-2", 1, 1, 0, 0, {"csv": 1, "xml": 0}, str(tmp_path), "second"
    )

    assert first.name == "summary_first.json"
    assert second.name == "summary_second.json"
    assert first.exists() and second.exists()
    assert json.loads(first.read_text(encoding="utf-8"))["file_id"] == "id-1"
    assert json.loads(second.read_text(encoding="utf-8"))["file_id"] == "id-2"


def test_valid_offer_dto_is_written_as_json(tmp_path, valid_offer_data):
    offer = Offer.model_validate(valid_offer_data)

    file_path = write_valid_offers([offer], str(tmp_path), "test")
    content = json.loads(file_path.read_text(encoding="utf-8"))

    assert content[0]["offer_id"] == "AN-51001"
    assert content[0]["price"] == 134200.50


def test_rejected_writer_supports_different_keys(tmp_path):
    rejected = [
        {"offer_id": "AN-1", "_errors": "Ошибка 1"},
        {"offer_id": "AN-2", "price": "abc", "_errors": "Ошибка 2"},
    ]

    file_path = write_rejected_offers(rejected, str(tmp_path), "test")

    with file_path.open("r", encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file, delimiter=";"))

    assert rows[1]["price"] == "abc"


def test_empty_rejected_report_contains_message(tmp_path):
    file_path = write_rejected_offers([], str(tmp_path), "empty")

    assert "Все записи валидны" in file_path.read_text(encoding="utf-8")
