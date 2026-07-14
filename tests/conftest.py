import pytest


@pytest.fixture
def valid_offer_data():
    return {
        "source": "csv",
        "operator": "unknown",
        "offer_id": "AN-51001",
        "hotel_code": "STAQM",
        "hotel_name": "Steigenberger Aqua Magic",
        "stars": 5,
        "country": "Египет",
        "region": "Хургада",
        "checkin": "2026-09-01",
        "nights": 7,
        "board": "AI",
        "adults": 2,
        "children": 0,
        "price": 134200.50,
        "currency": "RUB",
    }
