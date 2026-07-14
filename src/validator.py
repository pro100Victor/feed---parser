from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

from pydantic import ValidationError

from .models import Offer


ALLOWED_BOARD_TYPES = {"AI", "BB", "HB", "FB", "RO", "UAI", "UALL"}
ALLOWED_CURRENCIES = {"RUB", "USD", "EUR"}
REQUIRED_FIELDS = [
    "source",
    "operator",
    "offer_id",
    "hotel_code",
    "hotel_name",
    "stars",
    "country",
    "region",
    "checkin",
    "nights",
    "board",
    "adults",
    "children",
    "price",
    "currency",
]


def validate_offer(
    offer: Dict[str, Any],
) -> Tuple[Optional[Offer], List[str]]:
    """Проверяет запись и возвращает готовый DTO Offer либо список ошибок."""

    errors = []

    missing_fields = []

    for field in REQUIRED_FIELDS:
        if field not in offer:
            errors.append(f"Поле отсутствует: {field}")
            missing_fields.append(field)
        elif offer[field] in [None, ""] and field != "children":
            errors.append(f"Поле '{field}' пустое")

    # Без отсутствующих ключей дальнейшие проверки вызвали бы KeyError.
    if missing_fields:
        return None, errors

    stars = offer["stars"]
    if not isinstance(stars, int):
        errors.append(f"Значение stars должно быть целым числом, получено: {stars}")
    elif not 1 <= stars <= 5:
        errors.append(f"Значение stars должно быть от 1 до 5, получено: {stars}")

    try:
        datetime.strptime(offer["checkin"], "%Y-%m-%d")
    except (TypeError, ValueError):
        errors.append(
            f"Значение checkin в неправильном формате: {offer['checkin']}"
        )

    nights = offer["nights"]
    if not isinstance(nights, int):
        errors.append(f"Значение nights должно быть целым числом, получено: {nights}")
    elif nights <= 0:
        errors.append(f"Значение nights должно быть больше 0, получено: {nights}")

    board = offer["board"]
    if board not in ALLOWED_BOARD_TYPES:
        errors.append(f"board имеет неизвестное значение: {board}")

    adults = offer["adults"]
    if not isinstance(adults, int):
        errors.append(f"Значение adults должно быть целым числом, получено: {adults}")
    elif adults <= 0:
        errors.append(f"Значение adults должно быть больше 0, получено: {adults}")

    children = offer["children"]
    if not isinstance(children, int):
        errors.append(
            f"Значение children должно быть целым числом, получено: {children}"
        )
    elif children < 0:
        errors.append(
            f"Значение children не может быть отрицательным, получено: {children}"
        )

    price = offer["price"]
    if not isinstance(price, (int, float)):
        errors.append(f"Значение price должно быть числом, получено: {price}")
    elif price <= 0:
        errors.append(f"Значение price должно быть больше 0, получено: {price}")

    currency = offer["currency"]
    if currency not in ALLOWED_CURRENCIES:
        errors.append(f"Значение currency неизвестно: {currency}")

    if errors:
        return None, errors

    try:
        return Offer.model_validate(offer), []
    except ValidationError as validation_error:
        for error in validation_error.errors():
            field = ".".join(str(part) for part in error["loc"])
            errors.append(
                f"Поле '{field}' не соответствует DTO Offer: {error['msg']}"
            )

        return None, errors


def validate_offers(
    offers: List[Dict[str, Any]],
) -> List[Tuple[Optional[Offer], List[str]]]:
    """Проверяет сразу несколько предложений."""

    return [validate_offer(offer) for offer in offers]
