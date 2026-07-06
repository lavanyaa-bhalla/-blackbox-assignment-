# Investigation Summary

- Started by holding every parameter fixed except one and sweeping it
  across its full allowed range (weight, then distance, then category,
  then coupon, then express) to isolate each variable's effect before
  looking at interactions.
- **Wrong hypothesis #1:** the weight sweep looked linear at $40/kg up to
  about 13-14 kg, then seemed to switch to a *cheaper* rate (~$36/kg)
  above that. I initially assumed this was a genuine "heavy package"
  pricing tier with its own base and rate.
- The same shape showed up in the distance sweep (flat $2.50/km, then a
  cheaper rate above ~250-300 km), which was a red flag — two unrelated
  dimensions showing an identical pattern of "linear, then a sudden
  discount" suggested one shared cause rather than two coincidental
  tiering systems.
- **Wrong hypothesis #2 (disproved directly):** if it really were a
  "distance tier," the breakpoint distance should be the same regardless
  of weight. I tested the same distance range (285-290 km) at five
  different weights, and the breakpoint only showed up for one of them
  (weight=2 kg) — for the others, the price kept climbing at the
  original rate well past 290 km. That ruled out a fixed distance
  tier.
- The breakpoint for weight=2 kg landed exactly at a subtotal of
  `$800.00` (no discount) vs. `$800.01`+ (discounted) — a suspiciously
  round dollar figure — which led to the real rule: a flat **10% bulk
  discount applied whenever the computed price exceeds $800**, regardless
  of whether that's from a heavy package, a long distance, or both. This
  single rule fully explained both "tiers" I'd seen earlier — there was
  no such thing as a weight tier or distance tier at all.
- Found weight billing is rounded up to the nearest 0.5 kg (not billed at
  the exact input weight) by testing many non-multiple-of-0.5 values
  and noticing they all matched the price of the next 0.5 kg step up.
- Category testing showed `electronics` scales the price by a constant
  ratio (1.3×) across every weight/distance tried, while `fragile` adds a
  constant dollar amount ($150) regardless of order size — confirming one
  is a multiplier and the other a flat fee, rather than assuming based on
  a single data point.
- Tried a batch of guessed coupon codes; only the exact, case-sensitive
  string `"WELCOME10"` (matching the assignment's own example) had any
  effect, and it turned out to be a flat $100 off, not a percentage —
  confirmed by checking the dollar difference stayed constant across
  very different order sizes.
- Tested `express=True` vs `express=False` across dozens of hand-picked
  and randomized parameter combinations and never found a single case
  where it changed the price — concluded it's a documented parameter the
  engine doesn't actually use.
- Before finalizing, used two specific test cases to nail down the exact
  order rules combine in (whether the $800 check happens before or after
  the category adjustment, and whether the coupon is subtracted before or
  after the bulk discount) — both were confirmed by picking inputs where
  the two possible orderings would produce different, distinguishable
  results.
- Validated the final reimplementation (`my_quote.py`) against the real
  oracle across 3,000+ randomized inputs plus hand-picked edge cases
  (min/max weight and distance, every category, both coupon states, the
  exact $800 boundary) with zero mismatches before submitting.
