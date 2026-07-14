from src.normalizer import normalize


def test_normalize_uses_int_for_counts_and_float_for_price():
    source = [
        {
            "stars": " 5 ",
            "nights": "7",
            "adults": "2",
            "children": "0",
            "price": "134200.50",
        }
    ]

    result = normalize(source)[0]

    assert result["stars"] == 5
    assert isinstance(result["stars"], int)
    assert result["price"] == 134200.50
    assert isinstance(result["price"], float)


def test_invalid_number_is_preserved_for_validator():
    result = normalize([{"price": "abc", "nights": None}])[0]

    assert result["price"] == "abc"
    assert result["nights"] == ""
