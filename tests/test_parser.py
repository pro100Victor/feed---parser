import pytest
import tempfile
import os
import sys

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.parser import UniversalParser


class TestUniversalParser:
    """Тесты для универсального парсера"""

    @pytest.fixture
    def parser(self):
        """Фикстура - создает экземпляр парсера. Фикстура - это функция, которая подготавливает данные для теста"""
        return UniversalParser()

    @pytest.fixture
    def csv_file(self):
        """Создает временный CSV-файл для тестов"""
        with tempfile.NamedTemporaryFile(
                mode='w',
                suffix='.csv',
                delete=False,
                encoding='utf-8'
        ) as f:
            # Пишем тестовые данные
            f.write("offer_id;hotel_name;stars;country;region;checkin;nights;board;adults;children;price;currency\n")
            f.write("AN-51001;Rixos;5;Турция;Белек;2026-09-01;7;AI;2;0;100;RUB\n")
            f.write("AN-51002;Hilton;4;Турция;Анталья;2026-08-10;5;BB;2;1;80;USD\n")
        return f.name

    @pytest.fixture
    def xml_file(self):
        """Создает временный XML-файл"""
        with tempfile.NamedTemporaryFile(
                mode='w',
                suffix='.xml',
                delete=False,
                encoding='utf-8'
        ) as f:
            f.write('<?xml version="1.0" encoding="UTF-8"?>\n')
            f.write('<feed operator="PegasTouristik" currency="RUB">\n')
            f.write('    <offer id="PT-77001">\n')
            f.write('        <hotel code="RIXPB" name="Rixos Premium" stars="5"/>\n')
            f.write('        <country>Турция</country>\n')
            f.write('        <region>Белек</region>\n')
            f.write('        <checkin>2026-08-10</checkin>\n')
            f.write('        <nights>7</nights>\n')
            f.write('        <board>UAI</board>\n')
            f.write('        <adults>2</adults>\n')
            f.write('        <children>0</children>\n')
            f.write('        <price>289900</price>\n')
            f.write('    </offer>\n')
            f.write('</feed>\n')
        return f.name

    def test_parse_csv(self, parser, csv_file):
        """Тест парсинга CSV"""
        offers = parser.parse(csv_file)

        # Проверяем количество записей
        assert len(offers) == 2

        # Проверяем первую запись
        assert offers[0]['source'] == 'csv'
        assert offers[0]['operator'] == 'unknown'
        assert offers[0]['offer_id'] == 'AN-51001'
        assert offers[0]['hotel_name'] == 'Rixos'

        # Проверяем вторую запись
        assert offers[1]['offer_id'] == 'AN-51002'
        assert offers[1]['hotel_name'] == 'Hilton'

    def test_parse_xml(self, parser, xml_file):
        """Тест парсинга XML"""
        offers = parser.parse(xml_file)

        assert len(offers) == 1
        assert offers[0]['source'] == 'xml'
        assert offers[0]['operator'] == 'PegasTouristik'
        assert offers[0]['offer_id'] == 'PT-77001'
        assert offers[0]['hotel_name'] == 'Rixos Premium'

    def test_parse_unknown_format(self, parser):
        """Тест на неизвестный формат (должна быть ошибка)"""
        # Создаем временный .txt файл
        with tempfile.NamedTemporaryFile(
                suffix='.txt',
                delete=False
        ) as f:
            # pytest.raises() - проверяет, что возникает исключение
            with pytest.raises(ValueError, match="Неподдерживаемый формат"):
                parser.parse(f.name)

    def test_parse_file_not_found(self, parser):
        """Тест на отсутствие файла"""
        with pytest.raises(FileNotFoundError):
            parser.parse('non_existent_file.csv')