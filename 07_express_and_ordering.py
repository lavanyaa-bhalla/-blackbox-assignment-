"""
Step 8: Check the `express` parameter. Test it against many different
combinations of the other parameters (including a randomized sweep) to
make sure it isn't just "no effect in the cases I happened to try".

Step 9: Pin down the ORDER in which the rules combine (category
adjustment vs. bulk discount vs. coupon), using a case chosen so the
three orderings give three different answers.
"""
import random
from oracle import quote, reset_counter, queries_used

reset_counter()

print("-- express: fixed combos --")
combos = [
    (2, 100, "standard"), (0.5, 100, "standard"), (2, 100, "electronics"),
    (2, 100, "fragile"), (100, 5000, "standard"), (0.1, 1, "standard"),
]
for w, d, cat in combos:
    p_no = quote(weight_kg=w, distance_km=d, category=cat, express=False, coupon="")
    p_yes = quote(weight_kg=w, distance_km=d, category=cat, express=True, coupon="")
    print(f"  w={w} d={d} cat={cat} express=False:{p_no} express=True:{p_yes}")

print("-- express: 60 randomized combos (incl. coupon) --")
random.seed(42)
cats = ["standard", "electronics", "fragile", "books", "clothing", "food"]
mismatches = 0
for _ in range(60):
    w = round(random.uniform(0.1, 100), 2)
    d = round(random.uniform(1, 5000), 2)
    cat = random.choice(cats)
    coupon = random.choice(["", "WELCOME10"])
    p_no = quote(weight_kg=w, distance_km=d, category=cat, express=False, coupon=coupon)
    p_yes = quote(weight_kg=w, distance_km=d, category=cat, express=True, coupon=coupon)
    if p_no != p_yes:
        mismatches += 1
        print("  DIFFERENCE FOUND:", w, d, cat, coupon, p_no, p_yes)
print(f"  mismatches out of 60: {mismatches}")
# Finding: express never changes the price, across every combination
# tried, fixed or random. Conclusion: express has no observable effect.

print("-- ordering: category-adjustment vs. bulk-discount vs. coupon --")
# Chosen so pre-adjustment subtotal (650) is UNDER 800, but the
# electronics-adjusted subtotal (845) is OVER 800 -- this tells us
# whether the >800 check happens before or after the category step.
w, d, cat = 10, 100, "electronics"
p = quote(weight_kg=w, distance_km=d, category=cat, express=False, coupon="")
std_subtotal = 40 * w + 2.5 * d
after_category = std_subtotal * 1.3
print(f"  standard subtotal (no category adj) = {std_subtotal}")
print(f"  after electronics x1.3             = {after_category}")
print(f"  oracle price                       = {p}")
print(f"  after_category * 0.9 (predicted)    = {round(after_category*0.9, 2)}")
# Finding: oracle price matches after_category*0.9, NOT std_subtotal*0.9
# (which would be under 800 and get no discount at all). So the >800
# check happens AFTER the category adjustment.

# Chosen so we can tell whether coupon is subtracted before or after the
# 0.9 bulk discount.
w, d = 2, 290
p = quote(weight_kg=w, distance_km=d, category="standard", express=False, coupon="WELCOME10")
pre_discount = 40 * w + 2.5 * d
discount_then_subtract = round(pre_discount * 0.9 - 100, 2)
subtract_then_discount = round((pre_discount - 100) * 0.9, 2)
print(f"  pre-discount subtotal = {pre_discount}")
print(f"  oracle price with WELCOME10 = {p}")
print(f"  discount-then-subtract predicts = {discount_then_subtract}")
print(f"  subtract-then-discount predicts = {subtract_then_discount}")
# Finding: matches "discount-then-subtract" -- the coupon is applied
# LAST, after the bulk discount.

print("queries used:", queries_used())
