"""
Step 4: Same treatment for distance -- fix weight/category/express/coupon,
vary distance_km, and look for a similar "tier break".
"""
from oracle import quote, reset_counter, queries_used

reset_counter()
print("distance sweep, weight=2, standard, express=False, coupon=''")
for d in [1, 5, 10, 20, 50, 75, 100, 150, 200, 250, 300, 400, 500,
          750, 1000, 1500, 2000, 3000, 4000, 5000]:
    p = quote(weight_kg=2.0, distance_km=d, category="standard", express=False, coupon="")
    print(d, p)
print("queries used:", queries_used())

# Finding: rate looks like a flat 2.5/km up to somewhere between d=250 and
# d=300, then drops to what looks like a lower rate. Same pattern as the
# weight sweep -- suggests a SHARED cause rather than two independent
# "weight tier" and "distance tier" rules.
