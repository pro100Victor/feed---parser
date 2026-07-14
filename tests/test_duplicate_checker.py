from src.duplicate_checker import find_duplicates
from src.models import Offer


def test_same_offer_id_is_duplicate(valid_offer_data):
    first = Offer.model_validate(valid_offer_data)
    second_data = valid_offer_data.copy()
    second_data["hotel_code"] = "OTHER"
    second = Offer.model_validate(second_data)

    unique, duplicates = find_duplicates([first, second])

    assert unique == [first]
    assert len(duplicates) == 1
    assert duplicates[0]["offer_id"] == "AN-51001"
    assert duplicates[0]["_duplicate_reason"] == "Дубликат offer_id: AN-51001"


def test_same_trip_with_different_offer_ids_is_not_duplicate(valid_offer_data):
    first = Offer.model_validate(valid_offer_data)
    second_data = valid_offer_data.copy()
    second_data["offer_id"] = "AN-51003"
    second = Offer.model_validate(second_data)

    unique, duplicates = find_duplicates([first, second])

    assert unique == [first, second]
    assert duplicates == []
