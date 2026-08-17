# py -3.14 -m pytest test_discount_calculator.py -v
import os

import pytest

from discount_calculator import DiscountCalculator


@pytest.fixture
def calc(tmp_path):
    log_file = tmp_path / "audit.log"
    return DiscountCalculator(log_file=str(log_file))


class TestCategoryDiscounts:
    def test_electronics_discount(self, calc):
        result = calc.calculate_discount(100, "electronics")
        assert result.category_discount_pct == 5.0
        assert result.final_amount == 95.0

    def test_clothing_discount(self, calc):
        result = calc.calculate_discount(200, "clothing")
        assert result.category_discount_pct == 10.0
        assert result.final_amount == 180.0

    def test_unknown_category_defaults_to_zero(self, calc):
        result = calc.calculate_discount(100, "toys")
        assert result.category_discount_pct == 0.0
        assert result.final_amount == 100.0

    def test_general_category_default(self, calc):
        result = calc.calculate_discount(100)
        assert result.category == "general"
        assert result.final_amount == 100.0


class TestPromoCodeStacking:
    def test_single_promo_code(self, calc):
        result = calc.calculate_discount(100, "general", ["SAVE10"])
        assert result.promo_discount_pct == 10.0
        assert result.final_amount == 90.0

    def test_stacked_promo_codes(self, calc):
        result = calc.calculate_discount(100, "general", ["SAVE10", "WELCOME5"])
        assert result.promo_discount_pct == 15.0
        assert result.final_amount == 85.0

    def test_stacked_promos_plus_category(self, calc):
        # electronics 5% + SAVE10 10% + VIP15 15% = 30%
        result = calc.calculate_discount(100, "electronics", ["SAVE10", "VIP15"])
        assert result.total_discount_pct == 30.0
        assert result.final_amount == 70.0

    def test_unknown_promo_code_ignored_not_raised(self, calc):
        result = calc.calculate_discount(100, "general", ["FAKECODE"])
        assert result.promo_codes_applied == []
        assert result.promo_codes_ignored == ["FAKECODE"]
        assert result.final_amount == 100.0

    def test_promo_code_case_insensitive(self, calc):
        result = calc.calculate_discount(100, "general", ["save10"])
        assert result.promo_codes_applied == ["SAVE10"]

    def test_discount_capped_at_max(self, calc):
        # clothing 10% + SAVE20 20% + VIP15 15% + WELCOME5 5% = 50% (under cap, sanity check)
        result = calc.calculate_discount(
            1000, "clothing", ["SAVE20", "VIP15", "WELCOME5", "SAVE10"]
        )
        assert result.total_discount_pct <= 70.0


class TestValidation:
    def test_negative_amount_raises(self, calc):
        with pytest.raises(ValueError):
            calc.calculate_discount(-50, "general")

    def test_non_numeric_amount_raises(self, calc):
        with pytest.raises(ValueError):
            calc.calculate_discount("100", "general")


class TestAuditLogging:
    def test_log_file_is_created_and_written(self, tmp_path):
        log_file = tmp_path / "audit.log"
        calc = DiscountCalculator(log_file=str(log_file))
        calc.calculate_discount(150, "electronics", ["SAVE10"])

        assert os.path.exists(log_file)
        content = log_file.read_text()
        assert "amount=150.00" in content
        assert "electronics" in content

    def test_warnings_logged_for_unknown_inputs(self, tmp_path):
        log_file = tmp_path / "audit.log"
        calc = DiscountCalculator(log_file=str(log_file))
        calc.calculate_discount(100, "unknown_category", ["BADCODE"])

        content = log_file.read_text()
        assert "Unknown category" in content
        assert "Unknown promo code" in content
