"""
Step 3: Check whether weight is billed in increments (rounded) rather
than used raw, by testing many non-multiple-of-0.5 weights.
"""
from oracle import quote, reset_counter, queries_used

reset_counter()
tests = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 1.1, 1.2, 1.3, 1.4, 1.5,
         2.1, 2.3, 2.7, 2.9, 10.1, 10.2, 10.4, 10.5, 10.6, 10.9]
for w in tests:
    p = quote(weight_kg=w, distance_km=100.0, category="standard", express=False, coupon="")
    print(w, p)
print("queries used:", queries_used())

# Finding: all weights between two consecutive multiples of 0.5 give the
# SAME price as the upper multiple (e.g. 1.1-1.5 all price like 1.5kg,
# but 0.6 already prices like 1.0kg). This confirms: billed_weight =
# ceil(weight_kg * 2) / 2 (round UP to the next 0.5kg).
