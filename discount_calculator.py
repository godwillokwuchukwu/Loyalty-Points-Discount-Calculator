"""
Advanced Discount Calculator
=============================

Extends a basic discount calculator to support:
    * Stacked promo codes
    * Category-specific discounts (electronics, clothing, etc.)
    * Audit logging of every calculation to a file
"""

import logging
import uuid
from dataclasses import dataclass, field
from typing import Dict, List, Optional


# ---------------------------------------------------------------------------
# Configuration / constants
# ---------------------------------------------------------------------------

# Category -> flat discount fraction (e.g. 0.05 == 5% off)
CATEGORY_DISCOUNTS: Dict[str, float] = {
    "electronics": 0.05,
    "clothing": 0.10,
    "grocery": 0.02,
    "home": 0.07,
    "general": 0.0,
}

# Promo code -> discount fraction. Codes stack additively.
PROMO_CODES: Dict[str, float] = {
    "SAVE10": 0.10,
    "SAVE20": 0.20,
    "WELCOME5": 0.05,
    "VIP15": 0.15,
}

# Safety cap so stacked discounts can never make an item free (or negative)
MAX_TOTAL_DISCOUNT = 0.70  # 70%


@dataclass
class DiscountResult:
    """Structured result of a discount calculation, useful for audit logs."""

    original_amount: float
    category: str
    category_discount_pct: float
    promo_codes_applied: List[str]
    promo_codes_ignored: List[str]
    promo_discount_pct: float
    total_discount_pct: float
    discount_amount: float
    final_amount: float


class DiscountCalculator:
    """
    Calculates discounts with support for stacked promo codes and
    category-specific rules, logging every calculation for auditing.
    """

    def __init__(self, log_file: str = "discount_audit.log", log_to_console: bool = False):
        # Use a uuid rather than id(self) for the logger name: id() is a
        # memory address that Python can and does reuse once an earlier
        # instance is garbage collected. Since logging.getLogger() caches
        # loggers globally by name, an id() collision would silently hand
        # a new instance a stale logger/handler still pointing at an old
        # (possibly deleted) log file - a subtle and hard-to-reproduce bug.
        self.logger = logging.getLogger(f"{__name__}.{uuid.uuid4().hex}")
        self.logger.setLevel(logging.INFO)
        self.logger.propagate = False

        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(message)s", datefmt="%Y-%m-%d %H:%M:%S"
        )
        file_handler = logging.FileHandler(log_file)
        file_handler.setFormatter(formatter)
        self.logger.addHandler(file_handler)

        if log_to_console:
            console_handler = logging.StreamHandler()
            console_handler.setFormatter(formatter)
            self.logger.addHandler(console_handler)

    def calculate_discount(
        self,
        amount: float,
        category: str = "general",
        promo_codes: Optional[List[str]] = None,
    ) -> DiscountResult:
        """
        Calculate the final price after applying category and stacked
        promo-code discounts.

        Args:
            amount: Original purchase amount (must be >= 0).
            category: Product category, used to look up a base discount.
                Unknown categories default to 0% (logged as a warning).
            promo_codes: List of promo code strings to stack. Unknown
                codes are ignored (logged as a warning) rather than
                raising an error.

        Returns:
            A DiscountResult with the full breakdown of the calculation.

        Raises:
            ValueError: If amount is negative or not numeric.
        """
        if isinstance(amount, bool) or not isinstance(amount, (int, float)):
            raise ValueError(f"amount must be a number, got {type(amount).__name__}")
        if amount < 0:
            raise ValueError("amount cannot be negative")

        promo_codes = promo_codes or []
        category_key = (category or "general").strip().lower()

        category_discount = CATEGORY_DISCOUNTS.get(category_key)
        if category_discount is None:
            self.logger.warning(
                "Unknown category '%s' - defaulting to 0%% category discount", category
            )
            category_discount = 0.0

        applied, ignored, promo_discount = [], [], 0.0
        for code in promo_codes:
            code_key = (code or "").strip().upper()
            if code_key in PROMO_CODES:
                applied.append(code_key)
                promo_discount += PROMO_CODES[code_key]
            else:
                ignored.append(code)
                self.logger.warning("Unknown promo code '%s' - ignored", code)

        total_discount = min(category_discount + promo_discount, MAX_TOTAL_DISCOUNT)
        discount_amount = round(amount * total_discount, 2)
        final_amount = round(amount - discount_amount, 2)

        result = DiscountResult(
            original_amount=amount,
            category=category_key,
            category_discount_pct=round(category_discount * 100, 2),
            promo_codes_applied=applied,
            promo_codes_ignored=ignored,
            promo_discount_pct=round(promo_discount * 100, 2),
            total_discount_pct=round(total_discount * 100, 2),
            discount_amount=discount_amount,
            final_amount=final_amount,
        )

        self.logger.info(
            "amount=%.2f category=%s promos_applied=%s promos_ignored=%s "
            "total_discount=%.2f%% discount_amount=%.2f final_amount=%.2f",
            amount, category_key, applied, ignored,
            result.total_discount_pct, discount_amount, final_amount,
        )

        return result


if __name__ == "__main__":
    calc = DiscountCalculator(log_file="discount_audit.log", log_to_console=True)
    r = calc.calculate_discount(200, "electronics", ["SAVE10", "VIP15", "FAKECODE"])
    print(r)