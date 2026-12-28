"""Rule-compliance checks + seeded simulation sanity check."""
import random
from strategy import bid, Bot

# Rule compliance over the full input grid.
for units in range(1, 6):
    for ceiling in range(8, 29):
        for cap in range(0, 25):
            for left in range(1, 31):
                b = bid(units, ceiling, cap, left)
                assert b == bid(units, ceiling, cap, left)  # deterministic
                if b is not None:
                    assert 3 * units < b <= ceiling, (units, ceiling, cap, left, b)
                    assert units <= cap
print("grid compliance OK")

def duel(orders, opp, seat_priority_mine):
    me, op = Bot(), Bot()
    my_profit = op_profit = 0
    for i, (units, ceiling) in enumerate(orders):
        left = len(orders) - i
        mine = bid(units, ceiling, me.capacity_left, left)
        theirs = opp(units, ceiling, op.capacity_left, left)
        if mine is None and theirs is None:
            continue
        if theirs is None or (mine is not None and (mine < theirs or (mine == theirs and seat_priority_mine))):
            me.capacity_left -= units; my_profit += mine - 3 * units
        else:
            op.capacity_left -= units; op_profit += theirs - 3 * units
    return my_profit, op_profit, me.capacity_left

def fixed(shade):
    def f(units, ceiling, cap, left):
        cost = 3 * units
        if ceiling <= cost or units > cap: return None
        return min(ceiling, cost + max(1, round((ceiling - cost) * shade)))
    return f

rng = random.Random(20261228)
opponents = {"shade15": fixed(0.15), "shade40": fixed(0.40), "shade70": fixed(0.70), "mirror": bid}
for name, opp in opponents.items():
    mp = op_ = unused = 0
    for _ in range(500):
        orders = [(rng.randint(1, 5), rng.randint(8, 28)) for _ in range(30)]
        for seat in (True, False):  # seats swapped, same orders
            a, b, u = duel(orders, opp, seat)
            mp += a; op_ += b; unused += u
    n = 1000
    print(f"{name}: my profit/duel {mp/n:.1f}, opp {op_/n:.1f}, unused cap {unused/n:.2f}")
