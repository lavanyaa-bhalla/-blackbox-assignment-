"""
Step 1: How does price change with weight alone?

Fix distance/category/express/coupon, vary weight_kg across its full
allowed range (0.1 to 100), and look at the differences between
consecutive prices.
"""
from oracle import quote, reset_counter, queries_used

reset_counter()
print("weight sweep, distance=100, standard, express=False, coupon=''")
prev = None
for w in [0.1, 0.5, 1, 1.5, 2, 2.5, 3, 4, 5, 6, 7, 8, 9, 10, 15, 20, 25, 30, 50, 75, 100]:
    p = quote(weight_kg=w, distance_km=100.0, category="standard", express=False, coupon="")
    delta = None if prev is None else round(p - prev, 3)
    print(f"  w={w:<6} price={p:<10} delta_from_prev={delta}")
    prev = p
print("queries used:", queries_used())

# Finding: looks linear (+40 per 0.5kg => 40/kg) until somewhere between
# w=10 and w=15, where it suddenly looks like a different, lower rate.
# See 02_weight_breakpoint.py for the follow-up.
