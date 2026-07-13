def normalize(offers):
    """Нормализует список предложений"""

    numeric_fields = {'stars', 'nights', 'adults', 'children', 'price'}
    normalized = []

    for offer in offers:
        new_offer = {}
        for key, value in offer.items():

            if value is None:
                value = ''


            if isinstance(value, str):
                value = value.strip()


            if key in numeric_fields and value != '':
                try:
                    value = int(value)
                except ValueError:

                    pass

            new_offer[key] = value
        normalized.append(new_offer)

    return normalized