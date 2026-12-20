"""Words, legality, defects, traps, sites and births (paper §2–§3).

A word is a tuple of integers. 0 is the seed Z. Birth m adds +m and its mate -m.
The integers record birth order and pairing only: rank(x) = |x| is the age rank,
0 is the oldest, and "older than" is the one relation the labels encode.
"""
from math import factorial
from typing import Iterator, List, Tuple

Word = Tuple[int, ...]
SEED: Word = (0,)


def depth(w: Word) -> int:
    """Number of completed births."""
    return (len(w) - 1) // 2


def is_legal(w: Word) -> bool:
    """Every positive is immediately followed by a symbol of strictly smaller rank."""
    last = len(w) - 1
    return all(not (x > 0 and (i == last or abs(w[i + 1]) >= x)) for i, x in enumerate(w))


def defects(w: Word) -> frozenset:
    """Labels k whose -k is immediately followed by a symbol of rank at most k
    (an older symbol or its own mate). A final negative is never defective."""
    return frozenset(-w[i] for i in range(len(w) - 1) if w[i] < 0 and abs(w[i + 1]) <= -w[i])


def traps(w: Word) -> frozenset:
    """Defective labels whose negative has an immediate predecessor that is nonpositive."""
    return frozenset(-w[i] for i in range(1, len(w) - 1)
                     if w[i] < 0 and abs(w[i + 1]) <= -w[i] and w[i - 1] <= 0)


def is_clean(w: Word) -> bool:
    return not defects(w)


def boxes(w: Word) -> List[Tuple[int, Tuple[int, ...]]]:
    """Boxes in word order: (terminator label j, run of positives just before it).
    Box j ends in -j; box 0 ends in Z."""
    out, run = [], []
    for x in w:
        if x > 0:
            run.append(x)
        else:
            out.append((-x, tuple(run)))
            run = []
    return out


def run_lengths(w: Word) -> Tuple[int, ...]:
    return tuple(len(r) for _, r in boxes(w))


def sites(w: Word) -> int:
    """K: nonempty runs of positives preceded by a nonpositive symbol (a run at the head is excluded)."""
    return sum(1 for i in range(1, len(w)) if w[i] > 0 and w[i - 1] <= 0)


def positive_gaps(w: Word) -> List[int]:
    """Insertion indices open to the new positive: the head, and the gap after each nonfinal nonpositive."""
    return [g for g in range(len(w)) if g == 0 or w[g - 1] <= 0]


def negative_gaps(w: Word) -> List[int]:
    """Insertion indices open to the new negative: the head, and the gap after each nonpositive (final gap included)."""
    return [g for g in range(len(w) + 1) if g == 0 or w[g - 1] <= 0]


def insert_pair(w: Word, gp: int, gn: int) -> Word:
    """Child with +m in parent gap gp and -m in parent gap gn; -m comes first when the gaps coincide."""
    m = depth(w) + 1
    if gp == gn:
        return w[:gp] + (-m, m) + w[gp:]
    if gp > gn:
        return w[:gn] + (-m,) + w[gn:gp] + (m,) + w[gp:]
    return w[:gp] + (m,) + w[gp:gn] + (-m,) + w[gn:]


def children(w: Word) -> List[Word]:
    """All legal children, each exactly once (Proposition 3.1): m(m+1) of them before birth m."""
    return [insert_pair(w, gp, gn) for gp in positive_gaps(w) for gn in negative_gaps(w)]


def children_by_brute_force(w: Word) -> List[Word]:
    """Every legal placement of the next pair over all pairs of child slots (the definition; slow)."""
    m = depth(w) + 1
    size = len(w) + 2
    out = []
    for i in range(size):
        for j in range(size):
            if i != j:
                c = [None] * size
                c[i], c[j] = m, -m
                rest = iter(w)
                c = tuple(next(rest) if v is None else v for v in c)
                if is_legal(c):
                    out.append(c)
    return out


def parent(w: Word) -> Word:
    """Delete the newest pair."""
    m = depth(w)
    return tuple(x for x in w if abs(x) != m)


def layer(n: int) -> List[Word]:
    """All legal words with n births, stored (n!(n+1)! of them; keep n <= 5)."""
    words = [SEED]
    for _ in range(n):
        words = [c for w in words for c in children(w)]
    return words


def iter_layer(n: int) -> Iterator[Word]:
    """All legal words with n births, generated from the stored layer n-1 (use for n = 6)."""
    if n == 0:
        yield SEED
        return
    for w in layer(n - 1):
        yield from children(w)


def census(n: int) -> int:
    """n!(n+1)!: the number of legal words with n births."""
    return factorial(n) * factorial(n + 1)


def dumont_code(w: Word) -> Tuple[int, ...]:
    """0 -> 1, +i -> 2i, -i -> 2i+1 (§3.4)."""
    return tuple(1 if x == 0 else (2 * x if x > 0 else -2 * x + 1) for x in w)
