import pytest

from inn_tools import region_code, region_name, validate_inn
from inn_tools.region import REGIONS


@pytest.mark.parametrize("inn,code,name", [
    ("7707083893", 77, "город Москва"),
    ("7841438000", 78, "город Санкт-Петербург"),
    ("0264063018", 2, "Республика Башкортостан"),
])
def test_region_lookup(inn, code, name):
    assert region_code(inn) == code
    assert region_name(inn) == name


# ИНН органов власти, учреждений и «Норникеля»: регион ясен из названия, а
# коды сверены с реестром МСП — где на деле стоят на учёте компании с такими ИНН.

@pytest.mark.parametrize("inn,name", [
    ("9001001437", "Запорожская область"),
    ("9101003371", "Республика Крым"),
    ("9200000170", "город Севастополь"),
    ("9302000973", "Донецкая Народная Республика"),
    ("9402004097", "Луганская Народная Республика"),
    ("9500006938", "Херсонская область"),
    # вторые коды Москвы и Санкт-Петербурга
    ("9701193773", "город Москва"),
    ("9810003817", "город Санкт-Петербург"),
    # упразднённые автономные округа → субъект, в который они вошли
    ("8001011105", "Забайкальский край"),
    ("8107002975", "Пермский край"),
    ("8202016375", "Камчатский край"),
    ("8401005730", "Красноярский край"),
    ("8506009588", "Иркутская область"),
    ("8801010830", "Красноярский край"),
])
def test_region_by_tax_code(inn, name):
    assert validate_inn(inn)
    assert region_name(inn) == name


def test_region_unknown_code():
    # code 00 is not a real federal subject
    assert region_name("0012345678") is None


def test_region_bad_length():
    assert region_code("123") is None
    assert region_name("123") is None


def test_regions_table_sane():
    assert REGIONS[77] == "город Москва"
    assert all(1 <= code <= 99 for code in REGIONS)
    # 89 субъектов и Байконур, каждый по одному разу
    assert len(REGIONS) == len(set(REGIONS.values())) == 90

