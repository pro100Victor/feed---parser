from typing import Any, Dict, List, Tuple

from .models import Offer


def find_duplicates(
    offers: List[Offer],
) -> Tuple[List[Offer], List[Dict[str, Any]]]:
    """Оставляет первое предложение с каждым offer_id, остальные помечает дублями."""

    unique_offers = []
    duplicates = []
    ids = set()

    for offer in offers:
        offer_id = offer.offer_id

        if not offer_id:
            duplicate_offer = offer.model_dump()
            duplicate_offer["_duplicate_reason"] = "Отсутствует offer_id"
            duplicates.append(duplicate_offer)
            continue

        if offer_id in ids:
            duplicate_offer = offer.model_dump()
            duplicate_offer["_duplicate_reason"] = f"Дубликат offer_id: {offer_id}"
            duplicates.append(duplicate_offer)
        else:
            ids.add(offer_id)
            unique_offers.append(offer)

    return unique_offers, duplicates
