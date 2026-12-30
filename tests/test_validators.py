import pytest

from inn_tools import (
    is_placeholder,
    validate,
    validate_inn,
    validate_inn_fl,
    validate_inn_ul,
    validate_kpp,
    validate_ogrn,
    validate_ogrnip,
    validate_snils,
)


@pytest.mark.parametrize("inn", ["7707083893", "7 707 083 893", "7736207543"])
def test_inn_ul_valid(inn):
    assert validate_inn_ul(inn)
    assert validate_inn(inn)


@pytest.mark.parametrize("inn", ["7707083894", "770708389", "abcdefghij", ""])
def test_inn_ul_invalid(inn):
    assert not validate_inn_ul(inn)


@pytest.mark.parametrize("inn", ["772852855194", "500100732259"])
def test_inn_fl_valid(inn):
    assert validate_inn_fl(inn)
    assert validate_inn(inn)


@pytest.mark.parametrize("inn", ["772852855195", "500100732250"])
def test_inn_fl_invalid(inn):
    assert not validate_inn_fl(inn)


@pytest.mark.parametrize("ogrn", ["1027700132195", "1 027 700 132 195"])
def test_ogrn_valid(ogrn):
    assert validate_ogrn(ogrn)


@pytest.mark.parametrize("ogrn", ["1027700132194", "102770013219"])
def test_ogrn_invalid(ogrn):
    assert not validate_ogrn(ogrn)


def test_ogrnip_valid():
    assert validate_ogrnip("304500116000157")


def test_ogrnip_invalid():
    assert not validate_ogrnip("304500116000158")


@pytest.mark.parametrize("kpp", ["770701001", "7707AB001"])
def test_kpp_valid(kpp):
    assert validate_kpp(kpp)


@pytest.mark.parametrize("kpp", ["77070100", "770701ABC", "12345678"])
def test_kpp_invalid(kpp):
    assert not validate_kpp(kpp)


def test_kpp_lowercase_letters_normalized():
    # latin letters in positions 5-6 are valid and get upper-cased
    assert validate_kpp("7707ab001")


@pytest.mark.parametrize("snils", ["11223344595", "112-233-445 95"])
def test_snils_valid(snils):
    assert validate_snils(snils)


def test_snils_invalid():
    assert not validate_snils("11223344596")


# Сообщение ПФР от 21.02.2013, приложение 1, раздел 8: «Проверка контрольного
# числа Страхового номера проводится только для номеров больше номера
# 001-001-998». Ниже этой границы проверяется только формат.

@pytest.mark.parametrize("snils", [
    "001-001-998 64", "001-001-998 01", "001-001-998 02", "001-001-997 00", "000-000-001 99",
])
def test_snils_control_not_checked_up_to_001_001_998(snils):
    assert validate_snils(snils)
    assert validate(snils)


def test_snils_control_checked_from_001_001_999():
    assert validate_snils("001-001-999 65")
    assert not validate_snils("001-001-999 64")


def test_snils_low_number_still_needs_the_format():
    assert not validate_snils("001-001-998")
    assert not validate_snils("001-001-998 6")


@pytest.mark.parametrize("control", ["00", "01", "64"])
def test_snils_zero_account_is_a_filler(control):
    assert not validate_snils("000-000-000 " + control)


def test_dispatch_guess_by_length():
    assert validate("7707083893")            # INN UL
    assert validate("1027700132195")         # OGRN
    assert not validate("123")               # unknown length


def test_dispatch_explicit_kind():
    assert validate("770701001", kind="kpp")
    with pytest.raises(ValueError):
        validate("770701001", kind="bogus")


# Заглушки из одинаковых цифр: контрольная сумма у них сходится, поэтому
# без отдельной проверки они проходили как валидные. Так в ЕФРСБ записаны
# крымские предприятия 2014 года — ИНН 0000000000, ОГРН 0000000000102.

@pytest.mark.parametrize("value", ["0000000000", "000000000000"])
def test_placeholder_inn_rejected(value):
    assert is_placeholder(value)
    assert not validate_inn(value)


def test_placeholder_other_identifiers_rejected():
    assert not validate_ogrn("0000000000000")
    assert not validate_ogrnip("000000000000000")
    assert not validate_snils("00000000000")
    assert not validate_kpp("000000000")


def test_placeholder_does_not_reject_real_identifiers():
    assert validate_inn("7707083893")
    assert validate_ogrn("1027700132195")
    assert validate_kpp("770701001")
    assert not is_placeholder("7707083893")
