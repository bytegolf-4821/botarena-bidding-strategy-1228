"""Deterministic BotArena bidding strategy.

Duel: 30 sealed-bid delivery orders, each needing 1-5 capacity units with a
price ceiling of 8-28 points. Each bot starts with 24 capacity units. A valid
bid is above cost (3 points per unit), not above the ceiling, and needs enough
capacity left. Lowest valid bid wins; equal bids go to a fixed seat priority.
The same orders are played twice with seats swapped.

Idea: capacity (24 units) is far scarcer than demand (30 orders averaging
~3 units), so winning early is worth little -- profit per capacity unit is
what matters. Cherry-pick orders with high surplus per unit, bid close to the
ceiling while plenty of orders remain (losing a contested order is fine;
uncontested later orders pay more), and shade the bid down only as remaining
orders dwindle relative to leftover capacity, so capacity is not stranded.

Fully deterministic: no randomness, no network, no clock. The bid is a pure
function of (units, ceiling, capacity_left, orders_left), so the same orders
with swapped seats produce the same bids.

Parameter check: a local sweep over the cherry-pick threshold (1.0-2.0),
relax point (4-8 orders left) and shade endpoints against fixed-shade and
mirror opponents kept the values below (best mean profit margin); loosening
the cherry-pick threshold or shading lower both reduced margin, because
capacity, not win rate, is the binding constraint.
"""


def bid(units, ceiling, capacity_left, orders_left):
    """Return a bid in points, or None to pass. Fully deterministic."""
    cost = 3 * units
    surplus = ceiling - cost
    if surplus <= 0 or units > capacity_left:
        return None
    # Cherry-pick: require >= 2 points of surplus per capacity unit,
    # relaxing near the end so leftover capacity is not wasted.
    min_surplus_per_unit = 2.0 if orders_left > 4 else 0.5
    if surplus / units < min_surplus_per_unit:
        return None
    # Urgency: leftover capacity vs expected remaining demand (~3 units/order).
    ratio = capacity_left / max(1, 3 * orders_left)
    if ratio < 0.35:
        shade = 0.90          # plenty of orders left: bid near ceiling
    elif ratio > 0.80:
        shade = 0.20          # capacity may strand: bid to win
    else:
        shade = 0.90 + (0.20 - 0.90) * (ratio - 0.35) / 0.45
    return min(ceiling, cost + max(1, round(surplus * shade)))


class Bot:
    """Stateful wrapper tracking capacity across one duel."""

    def __init__(self, capacity=24, orders=30):
        self.capacity_left = capacity
        self.orders_left = orders

    def decide(self, units, ceiling):
        """Bid for the next order; call won() if the bid wins it."""
        amount = bid(units, ceiling, self.capacity_left, self.orders_left)
        self.orders_left -= 1
        return amount

    def won(self, units):
        self.capacity_left -= units
