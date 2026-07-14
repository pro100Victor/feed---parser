import csv
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import List, Dict, Any

CSV_REQUIRED_COLUMNS = [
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


def clean_value(value):
    """
    Очищает значение из CSV.

    Если значение None, возвращает пустую строку.
    Если значение есть, убирает лишние пробелы по краям.
    """
    if value is None:
        return ""
    return value.strip()


def check_csv_columns(fieldnames):
    """
    Проверяет, что в CSV-файле есть все обязательные колонки.
    """
    if fieldnames is None:
        raise ValueError("CSV-файл пустой или не содержит заголовков")

    missing_columns = []
    for column in CSV_REQUIRED_COLUMNS:
        if column not in fieldnames:
            missing_columns.append(column)

    if missing_columns:
        raise ValueError(
            "В CSV-файле не хватает колонок: " + ", ".join(missing_columns)
        )


class UniversalParser:
    """Универсальный парсер для CSV и XML файлов"""

    def parse(self, file_path: str) -> List[Dict[str, Any]]:
        """Определяет тип файла по расширению и парсит его"""
        file_path = Path(file_path)
        extension = file_path.suffix.lower()

        if extension == '.csv':
            return self._parse_csv(file_path)
        elif extension == '.xml':
            return self._parse_xml(file_path)
        else:
            raise ValueError(f"Неподдерживаемый формат: {extension}")

    def _parse_csv(self, file_path: Path) -> List[Dict[str, Any]]:
        """Парсит CSV-файл"""
        if not file_path.exists():
            raise FileNotFoundError(f"Файл не найден: {file_path}")

        offers = []

        with open(file_path, "r", encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file, delimiter=";")

            check_csv_columns(reader.fieldnames)

            for row in reader:
                offer = {
                    "source": "csv",
                    "operator": "unknown",
                    "offer_id": clean_value(row.get("offer_id")),
                    "hotel_code": clean_value(row.get("hotel_code")),
                    "hotel_name": clean_value(row.get("hotel_name")),
                    "stars": clean_value(row.get("stars")),
                    "country": clean_value(row.get("country")),
                    "region": clean_value(row.get("region")),
                    "checkin": clean_value(row.get("checkin")),
                    "nights": clean_value(row.get("nights")),
                    "board": clean_value(row.get("board")),
                    "adults": clean_value(row.get("adults")),
                    "children": clean_value(row.get("children")),
                    "price": clean_value(row.get("price")),
                    "currency": clean_value(row.get("currency")),
                }
                offers.append(offer)

        return offers

    def _parse_xml(self, file_path: Path) -> List[Dict[str, Any]]:
        """Парсит XML-файл"""
        if not file_path.exists():
            raise FileNotFoundError(f"Файл не найден: {file_path}")

        offers = []

        try:
            tree = ET.parse(file_path)
            root = tree.getroot()
        except ET.ParseError as e:
            raise ValueError(f"Ошибка парсинга XML: {e}")

        operator = root.get('operator', 'unknown').strip()
        currency = root.get('currency', 'RUB').strip()

        for offer_elem in root.findall('.//offer'):
            offer_id = offer_elem.get('id', '').strip()

            hotel_elem = offer_elem.find('hotel')
            if hotel_elem is not None:
                hotel_code = hotel_elem.get('code', '').strip()
                hotel_name = hotel_elem.get('name', '').strip()
                stars = hotel_elem.get('stars', '').strip()
            else:
                hotel_code = hotel_name = stars = ''

            offer = {
                "source": "xml",
                "operator": operator,
                "offer_id": offer_id,
                "hotel_code": hotel_code,
                "hotel_name": hotel_name,
                "stars": stars,
                "country": clean_value(offer_elem.findtext('country', '')),
                "region": clean_value(offer_elem.findtext('region', '')),
                "checkin": clean_value(offer_elem.findtext('checkin', '')),
                "nights": clean_value(offer_elem.findtext('nights', '')),
                "board": clean_value(offer_elem.findtext('board', '')),
                "adults": clean_value(offer_elem.findtext('adults', '')),
                "children": clean_value(offer_elem.findtext('children', '')),
                "price": clean_value(offer_elem.findtext('price', '')),
                "currency": currency,
            }
            offers.append(offer)

        return offers


# Создаем глобальный экземпляр
parser = UniversalParser()


def parse_file(file_path: str) -> List[Dict[str, Any]]:
    return parser.parse(file_path)


# === ТЕСТИРОВАНИЕ ===
if __name__ == "__main__":
    from pprint import pprint

    base_dir = Path(__file__).resolve().parent.parent
    data_dir = base_dir / "data"

    # Тестируем CSV
    csv_file = data_dir / "06_feed_operator.csv"
    if csv_file.exists():
        print(f"\n Тестируем CSV: {csv_file}")
        offers = parse_file(csv_file)
        print(f"Прочитано CSV-записей: {len(offers)}")
        if offers:
            print("Первая запись:")
            pprint(offers[0])

    # Тестируем XML
    xml_file = data_dir / "06_feed_operator.xml"
    if xml_file.exists():
        print(f"\n Тестируем XML: {xml_file}")
        offers = parse_file(xml_file)
        print(f"Прочитано XML-записей: {len(offers)}")
        if offers:
            print("Первая запись:")
            pprint(offers[0])
