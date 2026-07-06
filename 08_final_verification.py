"""
Step 10: Stress-test the final hypothesis (implemented in my_quote.py)
against the real oracle across thousands of random inputs plus hand-picked
edge cases, to look for any remaining mismatches before submitting.
"""
import random
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from oracle import quote as oracle_quote, reset_counter, queries_used
from my_quote import quote as my_quote

random.seed(1)
cats = ["standard", "electronics", "fragile", "books", "clothing", "food"]
mismatches = []
N = 3000
reset_counter()
for _ in range(N):
    w = round(random.uniform(0.1, 100), random.choice([1, 2, 3]))
    d = round(random.uniform(1, 5000), random.choice([1, 2, 3]))
    cat = random.choice(cats)
    exp = random.choice([True, False])
    coupon = random.choice(["", "WELCOME10", "welcome10", "SAVE10", "  "])
    o = oracle_quote(weight_kg=w, distance_km=d, category=cat, express=exp, coupon=coupon)
    m = my_quote(weight_kg=w, distance_km=d, category=cat, express=exp, coupon=coupon)
    if o != m:
        mismatches.append((w, d, cat, exp, coupon, o, m))

edge_cases = [
    (0.1, 1, "standard", False, ""),
    (100, 5000, "electronics", True, "WELCOME10"),
    (0.1, 5000, "fragile", False, "WELCOME10"),
    (100, 1, "food", True, ""),
    (0.5, 1, "clothing", False, "WELCOME10"),
    (13.5, 1, "standard", False, ""),
    (2, 288, "standard", False, ""),   # exactly at the $800 threshold
    (2, 289, "standard", False, ""),   # just over the $800 threshold
]
for w, d, cat, exp, coupon in edge_cases:
    o = oracle_quote(weight_kg=w, distance_km=d, category=cat, express=exp, coupon=coupon)
    m = my_quote(weight_kg=w, distance_km=d, category=cat, express=exp, coupon=coupon)
    if o != m:
        mismatches.append((w, d, cat, exp, coupon, o, m))

print(f"Tested {N + len(edge_cases)} cases ({queries_used()} oracle queries)")
print(f"Mismatches: {len(mismatches)}")
for mm in mismatches[:20]:
    print(mm)
