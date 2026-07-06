"""
Step 2: Binary-search the apparent "tier change" seen in weight sweep.

Hypothesis at this point: weight pricing changes formula somewhere
around w=13.5 to w=14.
"""
from oracle import quote, reset_counter, queries_used

reset_counter()
for w in [13.5, 13.6, 13.7, 13.75, 13.8, 13.9, 13.95, 13.99, 14]:
    p = quote(weight_kg=w, distance_km=100.0, category="standard", express=False, coupon="")
    print(w, p)
print("queries used:", queries_used())

# Finding: the jump happens between 13.5 and 13.6, not at a "nice" weight
# value -- suspicious, because pricing breakpoints are usually round
# numbers. This hinted the break might not really be about weight at all.
