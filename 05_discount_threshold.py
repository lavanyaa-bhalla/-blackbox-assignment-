"""
Step 5: Binary-search the distance breakpoint the same way we did for
weight, then test the SAME breakpoint hypothesis across several
different weights to see if the breakpoint moves.

Key idea being tested: is this a "distance tier" (breakpoint should be
the same distance value no matter the weight) or something else (e.g. a
threshold on the total price, in which case the breakpoint distance
would shift depending on weight)?
"""
from oracle import quote, reset_counter, queries_used

reset_counter()
print("-- narrowing the breakpoint near d=289, weight=2 --")
for d in [280, 285, 286, 287, 288, 289, 290]:
    p = quote(weight_kg=2.0, distance_km=d, category="standard", express=False, coupon="")
    print(" ", d, p)

print("-- does the breakpoint distance change with weight? --")
for w in [0.5, 1, 2, 5, 10]:
    print(f"  weight={w}")
    for d in [285, 286, 287, 288, 289, 290]:
        p = quote(weight_kg=w, distance_km=d, category="standard", express=False, coupon="")
        print("   ", d, p)
print("queries used:", queries_used())

# Finding: the breakpoint is NOT a fixed distance -- it only showed up for
# weight=2 in the earlier sweep. For weight=1/5/10/0.5 nothing special
# happens near d=285-290. This rules out "distance tier" and points to a
# rule based on the computed subtotal itself.
#
# For weight=2, price(d=288) = 800.0 exactly, and price(d=289) drops.
# 800 is a suspiciously round number for a discount threshold.
# Testing the hypothesis "if subtotal > 800, multiply by 0.9":
#   d=289 pre-discount subtotal = 40*2 + 2.5*289 = 802.5
#   802.5 * 0.9 = 722.25  -> matches the actual oracle output exactly.
# This single rule (bulk discount over $800) explains BOTH the "weight
# tier" and "distance tier" observed earlier -- there was never a
# separate tier system, just this one threshold discount.
