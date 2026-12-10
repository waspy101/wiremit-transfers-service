from decimal import Decimal

from fees import calculate_fee


def test_cases_from_the_brief():
    assert calculate_fee(Decimal("10.00")) == Decimal("2.00")
    assert calculate_fee(Decimal("50.00")) == Decimal("2.00")
    assert calculate_fee(Decimal("66.67")) == Decimal("2.00")  # 3% is 2.0001, so the minimum applies
    assert calculate_fee(Decimal("100.00")) == Decimal("3.00")
    assert calculate_fee(Decimal("1000.00")) == Decimal("30.00")


def test_percentage_used_above_the_minimum():
    assert calculate_fee(Decimal("70.00")) == Decimal("2.10")


def test_rounds_to_cents():
    assert calculate_fee(Decimal("75.50")) == Decimal("2.27")  # 2.265 rounds up


def test_works_with_int_and_float_input():
    assert calculate_fee(100) == Decimal("3.00")
    assert calculate_fee(66.67) == Decimal("2.00")
