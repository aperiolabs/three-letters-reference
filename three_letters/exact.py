"""Exact laws and classical numbers used in the paper (§3–§6). Fractions throughout."""
from fractions import Fraction as Q
from functools import lru_cache
from math import comb, factorial
from typing import List


def transition_counts(m: int, d: int):
    """Children of a parent with d defects, before birth m, by change in defects (-1, 0, +1) (§3.3)."""
    return d * d, m + 2 * d * (m - d), (m - d) ** 2


def clean_counts(N: int) -> List[int]:
    """T_0..T_N, clean words by depth, from the transition counts (big integers)."""
    row, out = [1], [1]
    for m in range(1, N + 1):
        nxt = [0] * (m + 1)
        for d, x in enumerate(row):
            if x:
                down, stay, up = transition_counts(m, d)
                if d:
                    nxt[d - 1] += x * down
                nxt[d] += x * stay
                nxt[d + 1] += x * up
        row = nxt
        out.append(row[0])
    return out


@lru_cache(maxsize=None)
def bernoulli(m: int) -> Q:
    """B_m with B_1 = -1/2."""
    if m == 0:
        return Q(1)
    return -sum(comb(m + 1, k) * bernoulli(k) for k in range(m)) / (m + 1)


def genocchi_from_bernoulli(n: int) -> int:
    """|G_{2n+2}| = 2 (4^{n+1} - 1) |B_{2n+2}|, the classical Genocchi-Bernoulli relation."""
    v = 2 * (4 ** (n + 1) - 1) * abs(bernoulli(2 * n + 2))
    assert v.denominator == 1
    return v.numerator


@lru_cache(maxsize=None)
def eulerian(n: int, k: int) -> int:
    """A(n, k): permutations of n letters with k descents."""
    if n == 0:
        return 1 if k == 0 else 0
    if k < 0 or k >= n:
        return 0
    return (k + 1) * eulerian(n - 1, k) + (n - k) * eulerian(n - 1, k - 1)


# Defects, traps and sites under U (§4.3, §5.1)
def p_defect_born(k: int) -> Q:
    return Q(k, k + 1)


def p_defect_survives(k: int, n: int) -> Q:
    return Q(k * (k + 1), n * (n + 1))


def p_defect(k: int, n: int) -> Q:
    return Q(k * k, n * (n + 1))


def mean_defects(n: int) -> Q:
    return Q(2 * n + 1, 6)


def p_trap(k: int, n: int) -> Q:
    return Q(k * k * (k - 1), n * n * (n + 1))


def p_defective_empty_box(k: int, n: int) -> Q:
    return Q(k * k * (k - 1), (n - 1) * n * (n + 1))


def mean_traps(n: int) -> Q:
    return Q((n - 1) * (3 * n + 2), 12 * n)


def p_sites(n: int, k: int) -> Q:
    return Q(eulerian(n + 1, k), factorial(n + 1))


# Runs (§5.3)
def run_generating_function(n: int, z: Q) -> Q:
    """F_n(z) = E sum_i z^{h_i}, for z != 2."""
    prod = Q(1)
    for i in range(n):
        prod *= (z + i)
    return Q(n + 1) / (2 - z) + (1 - z) / (2 - z) * prod / factorial(n)


def run_generating_function_recurrence(n: int, z: Q) -> Q:
    f = Q(1)
    for m in range(1, n + 1):
        f = 1 + (1 + (z - 1) / m) * f
    return f


# Persistence under S (§4.2) and the tag hazard (§5.4)
def trap_free_bound(N: int) -> Q:
    out = Q(1)
    for n in range(1, N):
        out *= Q(n + 3, 2 * n + 3)
    return out


def s_tag_hazard(h: int, n: int) -> Q:
    return Q(1 + h, 2 * n + 3)
