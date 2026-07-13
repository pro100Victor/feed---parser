from typing import Dict, Any, List, Tuple


def find_duplicates(offers: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    unique_offers = []
    duplicates = []
    ids = set()

    for offer in offers:
        offer_id = offer.get('offer_id', '')

        if not offer_id:
            duplicate_offer = offer.copy()
            duplicate_offer['_duplicate_reason'] = 'Отсутствует offer_id'
            duplicates.append(duplicate_offer)
            continue

        if offer_id in ids:
            duplicate_offer = offer.copy()
            duplicate_offer['_duplicate_reason'] = f'Дубликат offer_id: {offer_id}'
            duplicates.append(duplicate_offer)
        else:
            ids.add(offer_id)
            unique_offers.append(offer)

    return unique_offers, duplicates

