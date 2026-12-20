"""Finite cross-checks of the proposed one-trap corollary. Use beside explore.py."""
from collections import Counter
from itertools import product
from math import factorial, gcd

import explore
from three_letters import grammar, placement, sector


def check(condition, detail):
    if not condition:
        raise AssertionError(detail)


def check_schedules(max_splits=8):
    """Visit every dated adjacent-split schedule, including branching histories."""
    seen = Counter()
    chains = Counter()
    expected = set()

    def visit(w, leaves, nodes):
        # leaves maps gap indices to paths. nodes maps split paths to birth labels.
        m = len(nodes)
        seen[m] += 1
        check(grammar.is_legal(w), w)
        check({p: i for i, p in leaves.items()} == sector.reconstruct(explore.roles(w)), w)
        traps = grammar.traps(w)
        tips = {k for p, k in nodes.items() if p + 'L' not in nodes and p + 'R' not in nodes}
        check(tips == traps, w)
        if len(traps) == 1:
            chains[m] += 1
            p = max(nodes, key=len)
            check(len(p) == m - 1 and p not in expected, (p, w))
            expected.add(p)
            check(explore.read_pair(explore.roles(w)) == sector.moves(p), (p, w))
            check(len(grammar.defects(w)) == 1 + p.count('L'), (p, w))
        if m == max_splits:
            return
        for gap, path in leaves.items():
            v = grammar.insert_pair(w, gap, gap)
            if len(traps) == 1:
                i = w.index(-next(iter(traps)))
                check((len(grammar.traps(v)) == 1) == (gap in (i, i + 1)), (w, v))
            new = {j if j < gap else j + 2: q for j, q in leaves.items() if j != gap}
            new.update({gap: path + 'L', gap + 1: path + 'R'})
            visit(v, new, {**nodes, path: m + 2})

    visit(grammar.insert_pair(grammar.SEED, 0, 1), {2: ''}, {})
    for m in range(max_splits + 1):
        check(seen[m] == factorial(m), m)
        check(chains[m] == (2 ** (m - 1) if m else 0), m)
    print(f"PASS  {sum(seen.values()):,} dated schedules, 0 through {max_splits} splits")
    print(f"PASS  {len(expected):,} one-trap schedules, one for each path up to depth {max_splits-1}")


def check_paths(depth=12):
    """Compare signs with arithmetic and nearest-first placement under both tie orders."""
    found = set()
    moves = 0
    for k in range(depth + 1):
        for letters in product('LR', repeat=k):
            path = ''.join(letters)
            w = explore.first_trap()
            for turn in path:
                w = explore.step(w, turn)
            z = explore.roles(w)
            ab = explore.read_pair(z)
            check(ab == sector.moves(path) and ab not in found, path)
            found.add(ab)
            check(len(grammar.traps(w)) == 1 and len(grammar.defects(w)) == 1 + path.count('L'), path)
            (label,) = grammar.traps(w)
            for turn, offset in [('L', 1), ('R', 2)]:
                child = explore.step(w, turn)
                check((label in grammar.defects(child)) == (turn == 'L'), path)
                check(grammar.traps(child) == {grammar.depth(child)}, path)
                start = w.index(-label) + offset
                for tie in (placement.FORWARD, placement.BACKWARD):
                    check(placement.nearest_first(w, start, tie) == child, path)
                    moves += 1
    for n in range(2, depth + 3):
        # The initial sum is two. Every move increases it by at least one.
        actual = {ab for ab in found if sum(ab) == n}
        coprime = {(a, n-a) for a in range(1, n) if gcd(a, n) == 1}
        check(actual == coprime, n)
        check((len(actual) == n-1) == all(n % d for d in range(2, n)), n)
    for k in range(41):
        check(explore.pair('L' * k) == (1, k + 1), k)
        check(explore.pair('R' * k) == (k + 1, 1), k)
    print(f"PASS  {len(found):,} distinct pairs through depth {depth}, {moves:,} nearest-first comparisons")
    print(f"PASS  ordered splits for sums 2 through {depth + 2} and signed differences -40 through 40")


if __name__ == '__main__':
    check_schedules()
    check_paths()
