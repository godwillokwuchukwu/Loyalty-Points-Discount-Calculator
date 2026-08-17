# py -3.14 -m pytest test_loyalty_calculator.py -v
from datetime import date

import pytest

from loyalty_calculator import (
    calculate_points,
    InvalidTierError,
    InvalidPurchaseAmountError,
)

SATURDAY = date(2026, 8, 15)
MONDAY = date(2026, 8, 17)


class TestBasePointCalculation:
    def test_bronze_tier(self):
        assert calculate_points("bronze", 100, is_member=False, purchase_date=MONDAY) == 100

    def test_silver_tier(self):
        assert calculate_points("silver", 100, is_member=False, purchase_date=MONDAY) == 150

    def test_gold_tier(self):
        assert calculate_points("gold", 100, is_member=False, purchase_date=MONDAY) == 200

    def test_tier_case_insensitive(self):
        assert calculate_points("GoLd", 50, is_member=False, purchase_date=MONDAY) == 100

    def test_zero_amount(self):
        assert calculate_points("gold", 0, is_member=True, purchase_date=SATURDAY) == 0


class TestWeekendBonus:
    def test_member_gets_double_points_on_weekend(self):
        assert calculate_points("bronze", 100, is_member=True, purchase_date=SATURDAY) == 200

    def test_non_member_no_bonus_on_weekend(self):
        assert calculate_points("bronze", 100, is_member=False, purchase_date=SATURDAY) == 100

    def test_member_no_bonus_on_weekday(self):
        assert calculate_points("bronze", 100, is_member=True, purchase_date=MONDAY) == 100

    def test_member_weekend_bonus_with_gold_tier(self):
        # 100 * 2.0 (gold) * 2 (weekend bonus) = 400
        assert calculate_points("gold", 100, is_member=True, purchase_date=SATURDAY) == 400

    def test_defaults_to_today_when_no_date_given(self):
        # Should not raise, regardless of what day it actually is
        result = calculate_points("bronze", 10, is_member=True)
        assert isinstance(result, int)


class TestValidation:
    def test_invalid_tier_raises(self):
        with pytest.raises(InvalidTierError):
            calculate_points("platinum", 100, is_member=False)

    def test_non_string_tier_raises(self):
        with pytest.raises(InvalidTierError):
            calculate_points(123, 100, is_member=False)

    def test_negative_amount_raises(self):
        with pytest.raises(InvalidPurchaseAmountError):
            calculate_points("bronze", -50, is_member=False)

    def test_non_numeric_amount_raises(self):
        with pytest.raises(InvalidPurchaseAmountError):
            calculate_points("bronze", "100", is_member=False)

    def test_non_bool_is_member_raises(self):
        with pytest.raises(InvalidPurchaseAmountError):
            calculate_points("bronze", 100, is_member="yes")


class TestReturnType:
    def test_returns_int_even_with_fractional_points(self):
        # silver: 33 * 1.5 = 49.5 -> should floor to 49
        result = calculate_points("silver", 33, is_member=False, purchase_date=MONDAY)
        assert result == 49
        assert isinstance(result, int)
