from typing import Dict, Any, List, Tuple
from datetime import datetime


allowed_board_types = ['AI', 'BB', 'HB', 'FB', 'RO', 'UAI', 'UALL']
allowed_currency = ['RUB', 'USD', 'EUR']


def validate_offer(offer):
    errors = []
    is_valid = True
    required_fields = ['source', 'operator', 'offer_id', 'hotel_code', 'hotel_name', 'stars', 'country', 'region', 'checkin', 'nights','board', 'adults', 'children', 'price', 'currency']

    for field in required_fields:
        if field not in offer:
            errors.append(f'Поле отсутствует: {field}')
            is_valid = False
        elif offer[field] in [None, '', 0] and field not in ['children']:
            errors.append(f"Поле '{field}' пустое")
            is_valid = False

    if not is_valid:
        return is_valid, errors

    if 'stars' in offer:
        stars = offer['stars']
        if not isinstance(stars, (int, float)):
            errors.append(f"Значение stars должно быть числом, получено: {stars}")
            is_valid = False
        elif stars < 1 or stars > 5:
            errors.append(f"Значение stars должно быть от 1 до 5, получено: {stars}")
            is_valid = False

    if 'checkin' in offer and offer['checkin']:
        try:
            datetime.strptime(offer['checkin'], '%Y-%m-%d')
        except (ValueError, TypeError):
            errors.append(f'Значение checkin в неправильном формате: {offer["checkin"]}')
            is_valid = False
    else:
        errors.append('Значение checkin пустое')
        is_valid = False

    if 'nights' in offer:
        nights = offer['nights']
        if not isinstance(nights, (int, float)):
            errors.append(f'Значение nights должно быть числом, получено: {type(nights)}')
            is_valid = False
        elif nights <= 0:
            errors.append(f'Значение nights должно быть больше 0, получено: {nights}')
            is_valid = False

    if 'board' in offer and offer['board']:
        board = offer['board']
        if board not in allowed_board_types:
            errors.append(f'board имеет неизвестное значение: {board}')
            is_valid = False
        elif not board:
            errors.append('Значение board пустое')
            is_valid = False

    if 'adults' in offer:
        adults = offer['adults']
        if not isinstance(adults, (int, float)):
            errors.append(f'Значение adults должно быть числом, получено: {type(adults)}')
            is_valid = False
        elif adults <= 0:
            errors.append(f'Значение adults должно быть больше 0, получено: {adults}')
            is_valid = False

    if 'children' in offer:
        children = offer['children']
        if not isinstance(children, (int, float)):
            errors.append(f'Значение children должно быть числом, получено: {type(children)}')
            is_valid = False
        elif children < 0:
            errors.append(f'Значение children не может быть отрицательным, получено: {children}')
            is_valid = False

    if 'price' in offer:
        price = offer['price']
        if not isinstance(price, (int, float)):
            errors.append(f'Значение price должно быть числом, получено: {type(price)}')
            is_valid = False
        elif price <= 0:
            errors.append(f'Значение price должно быть больше 0, получено: {price}')
            is_valid = False

    if 'currency' in offer and offer['currency']:
        currency = offer['currency']
        if currency not in allowed_currency:
            errors.append(f'Значение currency неизвестно: {currency}')
            is_valid = False
        elif not currency:
            errors.append('Значение currency пустое')
            is_valid = False

    return is_valid, errors


def validate_offers(offers: List[Dict[str, Any]]) -> List[Tuple[Dict[str, Any], List[str]]]:
    results = []

    for offer in offers:
        is_valid, errors = validate_offer(offer)
        results.append((offer, errors))

    return results







