"""
Step 6: Category effect (holding weight/distance fixed), then figure out
whether each category's effect is a multiplier or a flat fee by testing
it across several different weights/distances.

Step 7: Coupon effect -- try the one coupon mentioned in the assignment
example ("WELCOME10") plus assorted guesses, then quantify it precisely.
"""
from oracle import quote, reset_counter, queries_used

reset_counter()

print("-- category, weight=2, distance=100 --")
for c in ["standard", "electronics", "fragile", "books", "clothing", "food"]:
    p = quote(weight_kg=2.0, distance_km=100.0, category=c, express=False, coupon="")
    print(" ", c, p)
# standard/books/clothing/food all identical (330) -> these 4 are priced
# the same as each other. electronics (429) and fragile (480) differ.
# 429 / 330 = 1.3 exactly -> electronics looks like a 30% multiplier.

print("-- electronics across several weights (confirm multiplier, not flat fee) --")
for w in [0.5, 1, 2, 3, 5]:
    p = quote(weight_kg=w, distance_km=100.0, category="electronics", express=False, coupon="")
    std = 40 * w + 2.5 * 100
    print(f"  w={w} price={p} standard_subtotal={std} ratio={round(p/std,4)}")
# ratio is 1.3 every time -> confirmed multiplier, not a flat fee.

print("-- fragile across several weights (confirm flat fee, not multiplier) --")
for w in [0.5, 1, 2, 3, 5, 10]:
    p = quote(weight_kg=w, distance_km=100.0, category="fragile", express=False, coupon="")
    std = 40 * w + 2.5 * 100
    print(f"  w={w} price={p} standard_subtotal={std} diff={round(p-std,3)}")
# diff is a constant +150 every time -> confirmed flat handling fee.

print("-- coupon codes, weight=2, distance=100, standard --")
for coupon in ["", "WELCOME10", "SAVE20", "FREESHIP", "welcome10", "WELCOME10 ", "10OFF"]:
    p = quote(weight_kg=2.0, distance_km=100.0, category="standard", express=False, coupon=coupon)
    print(" ", repr(coupon), p)
# Only the exact string "WELCOME10" (case-sensitive, no extra whitespace)
# does anything.

print("-- quantify WELCOME10 discount across different subtotals --")
for w, d in [(1, 100), (5, 100), (10, 100), (2, 500)]:
    p_no = quote(weight_kg=w, distance_km=d, category="standard", express=False, coupon="")
    p_c = quote(weight_kg=w, distance_km=d, category="standard", express=False, coupon="WELCOME10")
    print(f"  w={w} d={d} no_coupon={p_no} with_coupon={p_c} diff={round(p_no-p_c,3)}")
# diff is a constant 100 every time -> flat $100 off, not a percentage.
print("queries used:", queries_used())
