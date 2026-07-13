import csv
import xml.etree.ElementTree as ET
import random
from datetime import datetime, timedelta
import os

# Список отелей (код, название, звезды)
HOTELS = [
    ("STAQM", "Steigenberger Aqua Magic", "5"),
    ("RIPB", "Rixos Premium Belek", "5"),
    ("HIRP", "Hilton Resort", "4"),
    ("MOVI", "Movenpick Resort", "5"),
    ("SUNB", "Sunrise Beach", "4"),
    ("GRAN", "Grand Resort", "5"),
    ("BEAC", "Beach Club", "3"),
    ("LUXO", "Luxor Hotel", "4"),
    ("JWV", "Jaz Makadi", "4"),
    ("HLG", "Hilton Hurghada", "5"),
]

# Список стран
COUNTRIES = ["Турция", "Египет", "ОАЭ", "Греция", "Кипр"]

# Словарь городов по странам
CITIES = {
    "Турция": ["Белек", "Анталья", "Кемер", "Сиде"],
    "Египет": ["Хургада", "Шарм-эль-Шейх", "Макади"],
    "ОАЭ": ["Дубай", "Абу-Даби"],
    "Греция": ["Афины", "Крит"],
    "Кипр": ["Айя-Напа", "Пафос"]
}

# Типы питания
BOARD_TYPES = ['AI', 'BB', 'HB', 'FB', 'RO', 'UAI', 'UALL']

# Валюты
CURRENCIES = ['RUB', 'USD', 'EUR']


def generate_csv(filename: str, count: int = 50000):
    """Генерирует CSV-файл с указанным количеством строк"""
    print(f"Генерация CSV с {count} строками...")

    with open(filename, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, delimiter=';')

        # Заголовки
        writer.writerow([
            'offer_id', 'hotel_code', 'hotel_name', 'stars',
            'country', 'region', 'checkin', 'nights',
            'board', 'adults', 'children', 'price', 'currency'
        ])

        # Начальная дата
        start_date = datetime(2026, 7, 1)

        # Генерируем count строк
        for i in range(count):
            # Выбираем случайный отель
            hotel = random.choice(HOTELS)

            # Выбираем случайную страну
            country = random.choice(COUNTRIES)

            # Выбираем случайный город
            region = random.choice(CITIES[country])

            # Генерируем дату заезда (случайный день в течение 6 месяцев)
            checkin = start_date + timedelta(days=random.randint(0, 180))

            # Создаем строку
            row = [
                f"AN-{i + 1:05d}",  # offer_id
                hotel[0],  # hotel_code
                hotel[1],  # hotel_name
                hotel[2],  # stars
                country,  # country
                region,  # region
                checkin.strftime('%Y-%m-%d'),  # checkin
                str(random.randint(3, 14)),  # nights
                random.choice(BOARD_TYPES),  # board
                str(random.randint(1, 4)),  # adults
                str(random.randint(0, 3)),  # children
                str(random.randint(10000, 500000)),  # price
                random.choice(CURRENCIES)  # currency
            ]
            writer.writerow(row)

    print(f"CSV создан: {filename} ({count} строк)")


def generate_xml(filename: str, count: int = 50000):
    """Генерирует XML-файл с указанным количеством предложений"""
    print(f"Генерация XML с {count} строками...")

    # Создаем корневой элемент
    root = ET.Element('feed', {
        'operator': 'PegasTouristik',
        'currency': 'RUB'
    })

    start_date = datetime(2026, 7, 1)

    # Генерируем count записей
    for i in range(count):
        hotel = random.choice(HOTELS)
        country = random.choice(COUNTRIES)
        region = random.choice(CITIES[country])
        checkin = start_date + timedelta(days=random.randint(0, 180))

        # Создаем offer
        offer = ET.SubElement(root, 'offer', {'id': f'PT-{i + 1:05d}'})

        # Добавляем hotel
        hotel_elem = ET.SubElement(offer, 'hotel', {
            'code': hotel[0],
            'name': hotel[1],
            'stars': hotel[2]
        })

        # Добавляем остальные поля
        ET.SubElement(offer, 'country').text = country
        ET.SubElement(offer, 'region').text = region
        ET.SubElement(offer, 'checkin').text = checkin.strftime('%Y-%m-%d')
        ET.SubElement(offer, 'nights').text = str(random.randint(3, 14))
        ET.SubElement(offer, 'board').text = random.choice(BOARD_TYPES)
        ET.SubElement(offer, 'adults').text = str(random.randint(1, 4))
        ET.SubElement(offer, 'children').text = str(random.randint(0, 3))
        ET.SubElement(offer, 'price').text = str(random.randint(10000, 500000))

    # Сохраняем XML
    tree = ET.ElementTree(root)
    tree.write(filename, encoding='utf-8', xml_declaration=True)

    print(f"XML создан: {filename} ({count} строк)")


if __name__ == "__main__":
    # Создаем папку data, если её нет
    os.makedirs('data', exist_ok=True)

    # Генерируем файлы
    generate_csv('data/06_feed_operator_large.csv', 50000)
    generate_xml('data/06_feed_operator_large.xml', 50000)

    print("\n Все файлы созданы!")
    print("data/06_feed_operator_large.csv (50 000 строк)")
    print("data/06_feed_operator_large.xml (50 000 строк)")