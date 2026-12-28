# How the strategy chooses a bid

Capacity (24 units) is far scarcer than demand (30 orders averaging ~3 units),
so profit per capacity unit matters more than win rate.

1. **Pass** when there is no surplus (`ceiling <= 3 * units`), when capacity
   is insufficient, or when surplus per unit is under 2 points (relaxing to
   0.5 with 4 or fewer orders left, so leftover capacity is not stranded).
2. **Bid near the ceiling** (cost + 90% of surplus) while plenty of orders
   remain relative to leftover capacity: losing a contested order is fine,
   because uncontested later orders pay more per unit.
3. **Shade down toward cost** (to cost + 20% of surplus) as remaining orders
   dwindle relative to leftover capacity, so capacity is spent rather than
   stranded at the end.

The bid is always above cost, never above the ceiling, and a pure function of
`(units, ceiling, capacity_left, orders_left)` — no randomness, no network,
no clock — so the same orders with seats swapped produce the same bids.

Sanity check (`test_strategy.py`): full-grid rule compliance, plus seeded
simulations vs fixed-shade and mirror opponents (orders uniform in the
brief's ranges, seats swapped). The brief does not state the order
distribution, so this checks the mechanism, not a forecast.
