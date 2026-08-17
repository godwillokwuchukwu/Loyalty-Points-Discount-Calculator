"""
Loyalty Points Calculator
==========================

Calculates loyalty points earned on a purchase based on customer tier,
purchase amount, and membership status (members get double points on
weekends).
"""

from datetime import date, datetime
from typing import Optional, Union

# ---------------------------------------------------------------------------
# Step 1: Tier multipliers as constants
# ---------------------------------------------------------------------------
TIER_MULTIPLIERS = {
    "bronze": 1.0,   # 1 point per $1
    "silver": 1.5,   # 1.5 points per $1
    "gold": 2.0,     # 2 points per $1
}

WEEKEND_BONUS_MULTIPLIER = 2  # members earn double points on weekends
WEEKEND_DAYS = {5, 6}  # Saturday=5, Sunday=6 (datetime.weekday())


class InvalidTierError(ValueError):
    """Raised when an unrecognized customer tier is supplied."""


class InvalidPurchaseAmountError(ValueError):
    """Raised when the purchase amount is not a valid non-negative number."""


def calculate_points(
    customer_tier: str,
    purchase_amount: Union[int, float],
    is_member: bool,
    purchase_date: Optional[date] = None,
) -> int:
    """
    Calculate total loyalty points earned on a purchase.

    Args:
        customer_tier: "bronze", "silver", or "gold" (case-insensitive).
        purchase_amount: Dollar amount of the purchase (must be >= 0).
        is_member: Whether the customer is an enrolled loyalty member.
        purchase_date: Date of purchase used to check for weekend bonus.
            Defaults to today if not supplied.

    Returns:
        Total points earned, rounded down to the nearest whole point.

    Raises:
        InvalidTierError: If customer_tier isn't a known tier.
        InvalidPurchaseAmountError: If purchase_amount is negative or
            not numeric.
    """
    # ---------------------------------------------------------------
    # Step 2: Validate inputs
    # ---------------------------------------------------------------
    if not isinstance(customer_tier, str):
        raise InvalidTierError(f"customer_tier must be a string, got {type(customer_tier).__name__}")

    tier_key = customer_tier.strip().lower()
    if tier_key not in TIER_MULTIPLIERS:
        valid = ", ".join(sorted(TIER_MULTIPLIERS))
        raise InvalidTierError(f"Unknown customer_tier '{customer_tier}'. Valid tiers: {valid}")

    if isinstance(purchase_amount, bool) or not isinstance(purchase_amount, (int, float)):
        raise InvalidPurchaseAmountError(
            f"purchase_amount must be a number, got {type(purchase_amount).__name__}"
        )
    if purchase_amount < 0:
        raise InvalidPurchaseAmountError("purchase_amount cannot be negative")

    if not isinstance(is_member, bool):
        raise InvalidPurchaseAmountError(
            f"is_member must be a boolean, got {type(is_member).__name__}"
        )

    if purchase_date is None:
        purchase_date = datetime.now().date()
    elif isinstance(purchase_date, datetime):
        purchase_date = purchase_date.date()
    elif not isinstance(purchase_date, date):
        raise InvalidPurchaseAmountError("purchase_date must be a date/datetime or None")

    # ---------------------------------------------------------------
    # Step 3: Calculate base points
    # ---------------------------------------------------------------
    base_points = purchase_amount * TIER_MULTIPLIERS[tier_key]

    # ---------------------------------------------------------------
    # Step 4: Apply weekend bonus if applicable (members only)
    # ---------------------------------------------------------------
    is_weekend = purchase_date.weekday() in WEEKEND_DAYS
    if is_member and is_weekend:
        base_points *= WEEKEND_BONUS_MULTIPLIER

    # ---------------------------------------------------------------
    # Step 5: Return integer points
    # ---------------------------------------------------------------
    return int(base_points)


if __name__ == "__main__":
    # Simple demo
    print(calculate_points("gold", 100, is_member=True, purchase_date=date(2026, 8, 15)))  # Saturday
    print(calculate_points("bronze", 50, is_member=False))
    print(calculate_points("Silver", 40, is_member=True, purchase_date=date(2026, 8, 17)))  # Monday
