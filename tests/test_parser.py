from pathlib import Path

import pytest

from src.parser import UniversalParser


@pytest.fixture
def parser():
    return UniversalParser()


@pytest.fixture
def csv_file(tmp_path: Path) -> Path:
    file_path = tmp_path / "offers.csv"
    file_path.write_text(
        "offer_id;hotel_code;hotel_name;stars;country;region;checkin;"
        "nights;board;adults;children;price;currency\n"
        "AN-51001;RIXPB;Rixos;5;Турция;Белек;2026-09-01;7;AI;2;0;100.50;RUB\n"
        "AN-51002;HILAN;Hilton;4;Турция;Анталья;2026-08-10;5;BB;2;1;80;USD\n",
        encoding="utf-8",
    )
    return file_path


@pytest.fixture
def xml_file(tmp_path: Path) -> Path:
    file_path = tmp_path / "offers.xml"
    file_path.write_text(
        """<?xml version="1.0" encoding="UTF-8"?>
<feed operator="PegasTouristik" currency="RUB">
    <offer id="PT-77001">
        <hotel code="RIXPB" name="Rixos Premium" stars="5"/>
        <country>Турция</country>
        <region>Белек</region>
        <checkin>2026-08-10</checkin>
        <nights>7</nights>
        <board>UAI</board>
        <adults>2</adults>
        <children>0</children>
        <price>289900.50</price>
    </offer>
</feed>
""",
        encoding="utf-8",
    )
    return file_path


def test_parse_csv(parser, csv_file):
    offers = parser.parse(csv_file)

    assert len(offers) == 2
    assert offers[0]["source"] == "csv"
    assert offers[0]["operator"] == "unknown"
    assert offers[0]["offer_id"] == "AN-51001"
    assert offers[0]["hotel_code"] == "RIXPB"
    assert offers[0]["hotel_name"] == "Rixos"
    assert offers[1]["offer_id"] == "AN-51002"


def test_parse_xml(parser, xml_file):
    offers = parser.parse(xml_file)

    assert len(offers) == 1
    assert offers[0]["source"] == "xml"
    assert offers[0]["operator"] == "PegasTouristik"
    assert offers[0]["offer_id"] == "PT-77001"
    assert offers[0]["hotel_name"] == "Rixos Premium"
    assert offers[0]["price"] == "289900.50"


def test_csv_without_required_column_raises_error(parser, tmp_path):
    file_path = tmp_path / "missing_hotel_code.csv"
    file_path.write_text(
        "offer_id;hotel_name;stars;country;region;checkin;nights;board;"
        "adults;children;price;currency\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="hotel_code"):
        parser.parse(file_path)


def test_parse_unknown_format(parser, tmp_path):
    file_path = tmp_path / "offers.txt"
    file_path.write_text("test", encoding="utf-8")

    with pytest.raises(ValueError, match="Неподдерживаемый формат"):
        parser.parse(file_path)


def test_parse_file_not_found(parser, tmp_path):
    with pytest.raises(FileNotFoundError):
        parser.parse(tmp_path / "missing.csv")


def test_malformed_xml_raises_clear_error(parser, tmp_path):
    file_path = tmp_path / "broken.xml"
    file_path.write_text("<feed><offer></feed>", encoding="utf-8")

    with pytest.raises(ValueError, match="Ошибка парсинга XML"):
        parser.parse(file_path)


def test_empty_xml_element_becomes_empty_string(parser, tmp_path):
    file_path = tmp_path / "empty.xml"
    file_path.write_text(
        """<feed operator="Test" currency="RUB">
<offer id="PT-1">
<hotel code="H1" name="Hotel" stars="5"/>
<country></country><region>Регион</region><checkin>2026-08-10</checkin>
<nights>7</nights><board>AI</board><adults>2</adults>
<children>0</children><price>100</price>
</offer>
</feed>""",
        encoding="utf-8",
    )

    assert parser.parse(file_path)[0]["country"] == ""
