"""
my_quote.py

A from-scratch reimplementation of oracle.quote(), derived entirely by
black-box experimentation (see SPEC.md and investigation_scripts/ for the
process). No part of oracle.py's implementation was inspected to produce
this file.

Pricing model, in order of application:
  1. Round weight up to the nearest 0.5 kg ("billed weight").
  2. subtotal = 40.0 * billed_weight + 2.5 * distance_km
  3. Category adjustment:
       - "electronics": subtotal *= 1.3          (30% surcharge)
       - "fragile":      subtotal += 150          (flat handling fee)
       - "standard" / "books" / "clothing" / "food": no change
  4. Bulk discount: if subtotal > 800, subtotal *= 0.9  (10% off)
  5. Coupon: if coupon == "WELCOME10", subtotal -= 100 (flat $100 off)
  6. Round to 2 decimal places.

`express` has no observed effect on price for any input tested (see
SPEC.md, "The express Parameter").
"""

import math

_BASE_RATE_PER_KG = 40.0
_BASE_RATE_PER_KM = 2.5
_ELECTRONICS_MULTIPLIER = 1.3
_FRAGILE_FLAT_FEE = 150.0
_BULK_DISCOUNT_THRESHOLD = 800.0
_BULK_DISCOUNT_MULTIPLIER = 0.9
_COUPON_CODE = "WELCOME10"
_COUPON_FLAT_DISCOUNT = 100.0


def _billed_weight(weight_kg: float) -> float:
    """Round weight up to the nearest 0.5 kg."""
    # Small epsilon guards against float noise (e.g. 0.1 + 0.2 style errors)
    # pushing a value like 2.4999999999999996 up into the wrong bracket.
    return math.ceil(round(weight_kg * 2, 8)) / 2


def quote(weight_kg, distance_km, category="standard", express=False, coupon=""):
    billed_weight = _billed_weight(weight_kg)

    subtotal = _BASE_RATE_PER_KG * billed_weight + _BASE_RATE_PER_KM * distance_km

    if category == "electronics":
        subtotal *= _ELECTRONICS_MULTIPLIER
    elif category == "fragile":
        subtotal += _FRAGILE_FLAT_FEE
    # "standard", "books", "clothing", "food" get no adjustment.

    if subtotal > _BULK_DISCOUNT_THRESHOLD:
        subtotal *= _BULK_DISCOUNT_MULTIPLIER

    if coupon == _COUPON_CODE:
        subtotal -= _COUPON_FLAT_DISCOUNT

    # `express` is intentionally unused: extensive testing showed it never
    # changes the price (see SPEC.md).

    return round(subtotal, 2)


if __name__ == "__main__":
    # Quick sanity check matching the example in the assignment API section.
    print(quote(2.0, 100, "standard"))
