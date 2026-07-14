from src.models import Offer
from src.validator import validate_offer, validate_offers


def test_valid_record_becomes_offer_dto(valid_offer_data):
    offer, errors = validate_offer(valid_offer_data)

    assert errors == []
    assert isinstance(offer, Offer)
    assert offer.price == 134200.50


def test_missing_field_is_rejected(valid_offer_data):
    valid_offer_data.pop("hotel_code")

    offer, errors = validate_offer(valid_offer_data)

    assert offer is None
    assert "Поле отсутствует: hotel_code" in errors


def test_business_rules_are_checked(valid_offer_data):
    valid_offer_data.update(
        {
            "stars": 6,
            "checkin": "01.09.2026",
            "nights": -1,
            "board": "XX",
            "adults": 0,
            "children": -1,
            "price": -100.0,
            "currency": "GBP",
        }
    )

    offer, errors = validate_offer(valid_offer_data)

    assert offer is None
    assert len(errors) >= 7


def test_wrong_numeric_type_is_rejected(valid_offer_data):
    valid_offer_data["price"] = "abc"

    offer, errors = validate_offer(valid_offer_data)

    assert offer is None
    assert any("price должно быть числом" in error for error in errors)


def test_pydantic_rejects_extra_dto_field(valid_offer_data):
    valid_offer_data["unexpected"] = "value"

    offer, errors = validate_offer(valid_offer_data)

    assert offer is None
    assert any("DTO Offer" in error for error in errors)


def test_validate_offers_handles_list(valid_offer_data):
    results = validate_offers([valid_offer_data])

    assert len(results) == 1
    assert isinstance(results[0][0], Offer)
