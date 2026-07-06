# SPEC: `quote()` Pricing Rules

This document describes every pricing rule discovered by black-box
experimentation against `oracle.quote()`. Each rule includes a plain-English
explanation and at least one example query/response pair that demonstrates
it. All examples were run directly against the oracle.

The rules are listed in the order they are actually applied, since order
matters (see "Rule interaction order" at the end).

## 1. Base price = weight charge + distance charge

Every quote starts from two simple linear charges that get added together:

- **$40 per kilogram** of billed weight (see rule 2 for what "billed"
  means)
- **$2.50 per kilometer** of distance (used exactly as given, no
  rounding)

```
base = 40 * billed_weight_kg + 2.5 * distance_km
```

**Example:** `quote(weight_kg=2.0, distance_km=1.0, category="standard", express=False, coupon="")`
→ `82.5` = 40×2 + 2.5×1

## 2. Weight is billed in 0.5 kg increments, rounded up

The oracle doesn't charge for your exact weight — it rounds *up* to the
next half-kilogram. A 0.6 kg package is billed as if it weighs 1.0 kg. A
1.1 kg package is billed as 1.5 kg. Anything from 0 up to 0.5 kg is billed
as the 0.5 kg minimum.

```
billed_weight_kg = ceil(weight_kg * 2) / 2
```

**Example:** `quote(weight_kg=0.6, ...)` and `quote(weight_kg=1.0, ...)`
(same distance/category/etc.) return the *same* price, because both round
up to 1.0 kg billed weight. Likewise `quote(weight_kg=0.1, ...)` and
`quote(weight_kg=0.5, ...)` both return `270.0` at distance=100 km,
standard category — both are billed as 0.5 kg.

## 3. Category adjustments

Only two of the six categories change the price; the rest are priced
identically to "standard":

| Category | Effect |
|---|---|
| `standard`, `books`, `clothing`, `food` | No adjustment |
| `electronics` | **+30% surcharge** — multiply the base by 1.3 |
| `fragile` | **Flat $150 handling fee** — added on top of the base |

**Example (electronics):** at weight=2kg, distance=100km, the standard
base is `330.0`. `quote(weight_kg=2.0, distance_km=100.0, category="electronics", ...)`
→ `429.0`, and `429.0 / 330.0 = 1.3` exactly, confirming a 30% multiplier
(not a flat surcharge — the ratio stays 1.3 at every weight/distance
tested, as long as no other rule kicks in).

**Example (fragile):** same base (`330.0`).
`quote(weight_kg=2.0, distance_km=100.0, category="fragile", ...)` →
`480.0`, and `480.0 - 330.0 = 150.0` exactly, confirming a flat fee (the
difference stays $150 at every weight/distance tested — a multiplier
would have made the gap grow with the base).

## 4. Bulk discount: 10% off orders over $800

If the price *after* the category adjustment exceeds $800, the whole
amount is discounted by 10% (multiplied by 0.9). This is **not** a
"weight tier" or "distance tier" — it only depends on the dollar total.
This rule is easy to mistake for two separate tiering systems (one for
heavy packages, one for long distances) because both large weight and
large distance can push the subtotal over $800 — see the investigation
summary for how this was untangled.

The threshold is strict: a subtotal of exactly `$800.00` gets no
discount; `$800.01` and above does.

**Example:** at weight=2kg (billed 2kg), the base at distance=288km is
`40×2 + 2.5×288 = 800.0` — exactly at the threshold, no discount, price
is `800.0`. One kilometer further, at distance=289km, the base is
`802.50`, which is over $800, so the price becomes `802.50 × 0.9 =
722.25` — exactly what the oracle returns.

## 5. Coupon: `WELCOME10` takes $100 off (flat, not a percentage)

The only coupon code with any effect is the exact, case-sensitive string
`"WELCOME10"` (extra whitespace, e.g. `"WELCOME10 "`, or different casing
like `"welcome10"`, does **not** work — those are treated the same as no
coupon at all). Every other string tried (`"SAVE20"`, `"FREESHIP"`,
`"10OFF"`, etc.) had no effect.

The discount is a **flat $100 off**, not a percentage — the same $100
was subtracted regardless of the size of the order in every test. Because
it's flat, it's possible to get a price under $0 on a very small order
(the oracle does not clamp the result to zero).

**Example:** `quote(weight_kg=2.0, distance_km=100.0, category="standard", express=False, coupon="WELCOME10")`
→ `230.0` (vs. `330.0` with no coupon — a difference of exactly 100).
And at a small order, `quote(weight_kg=0.5, distance_km=1.0, category="standard", express=False, coupon="WELCOME10")`
→ `-77.5`, confirming there's no floor at zero.

## 6. The `express` parameter has no effect

Despite being documented as a `bool` input, changing `express` from
`False` to `True` never changed the price in any test — not for any
weight, distance, category, or coupon combination, including a
60-case randomized sweep. It appears to be a documented parameter that
the pricing engine simply does not use.

**Example:** `quote(2.0, 100, "standard", express=False, coupon="")` and
`quote(2.0, 100, "standard", express=True, coupon="")` both return
`330.0`.

## Rule interaction order

The rules are applied in this exact order, which matters for two reasons
described below:

1. Compute `base = 40 * billed_weight + 2.5 * distance_km`
2. Apply category adjustment (×1.3 for electronics, +150 for fragile)
3. If the result from step 2 is `> 800`, multiply by 0.9
4. If `coupon == "WELCOME10"`, subtract 100
5. Round to 2 decimal places

**Order matters between steps 2 and 3:** a `weight=10kg, distance=100km,
electronics` order has a pre-category base of `650.0` (under $800, would
get no discount on its own), but after the ×1.3 electronics surcharge it
becomes `845.0` — over $800 — and *does* get the 10% discount, landing
at `760.50`. If the $800 check happened before the category adjustment,
the answer would be `845.0` (no discount) instead. The oracle's actual
answer confirms the check happens *after* the category step.

**Order matters between steps 3 and 4:** at `weight=2kg, distance=290km`,
the pre-discount base is `805.0`. With the `WELCOME10` coupon, the oracle
returns `624.50`, which matches `(805.0 × 0.9) − 100`, **not**
`(805.0 − 100) × 0.9 = 634.50`. This confirms the coupon is subtracted
*last*, after the bulk discount, not before it.

## Rounding

The final price is rounded to 2 decimal places using standard "round
half to even" (banker's) rounding, which is what Python's built-in
`round()` does. For example, a computed value of `45.625` comes out as
`45.62`, and `46.875` comes out as `46.88` — both round to the nearest
*even* digit in the hundredths place, not always up.

**Example:** `quote(weight_kg=0.5, distance_km=10.25, ...)` → `45.62`
(the un-rounded value is `20 + 25.625 = 45.625`).
