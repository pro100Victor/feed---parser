from typing import Any, Dict, List


INTEGER_FIELDS = {"stars", "nights", "adults", "children"}


def normalize(offers: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Убирает пробелы и приводит числовые поля к нужным типам."""

    normalized = []

    for offer in offers:
        new_offer = {}

        for key, value in offer.items():
            if value is None:
                value = ""

            if isinstance(value, str):
                value = value.strip()

            if key in INTEGER_FIELDS and value != "":
                try:
                    value = int(value)
                except (TypeError, ValueError):
                    # Неверное значение сохраняем: его объяснит валидатор.
                    pass
            elif key == "price" and value != "":
                try:
                    value = float(value)
                except (TypeError, ValueError):
                    # Например, строка "abc" попадет в отчет об ошибках.
                    pass

            new_offer[key] = value

        normalized.append(new_offer)

    return normalized
