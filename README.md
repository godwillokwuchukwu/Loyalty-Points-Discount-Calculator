# Loyalty Points & Discount Calculator

A small retail toolkit with two components:

1. **Loyalty Points Calculator** — computes points earned per purchase based on customer tier, with a weekend bonus for members.
2. **Advanced Discount Calculator** — applies category discounts and stacked promo codes, with full audit logging.

## Files

| File | Description |
|---|---|
| `loyalty_calculator.py` | `calculate_points()` function and tier constants |
| `discount_calculator.py` | `DiscountCalculator` class for stacked promo + category discounts |
| `test_loyalty_calculator.py` | Pytest suite for the points calculator |
| `test_discount_calculator.py` | Pytest suite for the discount calculator |

## Requirements

- Python 3.8+
- `pytest` (for running tests)

```bash
pip install pytest
```

## Usage

### Loyalty Points

```python
from loyalty_calculator import calculate_points

points = calculate_points("gold", 100, is_member=True)
print(points)  # 200 on a weekday, 400 on a weekend (member bonus)
```

**Rules:**
- Bronze: 1 point per $1
- Silver: 1.5 points per $1
- Gold: 2 points per $1
- Members earn **double points** on Saturdays and Sundays
- Points are always returned as a whole number (fractional points are floored)

Optionally pass `purchase_date=` (a `date` or `datetime`) to calculate for a specific day instead of today — useful for testing or backdated calculations.

### Discounts

```python
from discount_calculator import DiscountCalculator

calc = DiscountCalculator(log_file="discount_audit.log")
result = calc.calculate_discount(200, "electronics", ["SAVE10", "VIP15"])

print(result.final_amount)       # 140.0
print(result.total_discount_pct) # 30.0
```

**Rules:**
- Each category (`electronics`, `clothing`, `grocery`, `home`, `general`) has a base discount
- Promo codes (`SAVE10`, `SAVE20`, `WELCOME5`, `VIP15`) stack **additively** with the category discount and with each other
- Total discount is capped at **70%** so a purchase can never go free or negative
- Unknown categories or promo codes are **ignored, not rejected** — they're logged as warnings so a bad code doesn't break checkout
- Every calculation is written to the audit log file with a timestamp, inputs, and result

## Running the Tests

```bash
pytest -v
```

All 30 tests should pass, covering:
- Tier point rates and weekend bonus behavior
- Input validation (negative amounts, bad types, unknown tiers)
- Promo code stacking, capping, and case-insensitivity
- Unknown category/promo handling
- Audit log file creation and content

## Design Notes / Assumptions

- **70% discount cap** — arbitrary but sensible safety limit; adjust `MAX_TOTAL_DISCOUNT` in `discount_calculator.py` if your business rules differ.
- **Unknown inputs are logged, not fatal** — favors resilience at checkout over strict validation. Flip this to raise errors instead if you'd rather fail loudly.
- **Points always round down** — avoids overpaying customers on fractional point calculations.

## Possible Next Steps

- Add promo multipliers (e.g., 2x points weekends stacking with promo codes)
- Persist audit logs and point calculations to a database instead of a flat file
- Expose both calculators via a small API (Flask/FastAPI) for integration with a POS system
