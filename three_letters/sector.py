"""Recovering addition from signs (§7).

Start from P Z N and work only in the gap between Z and the final N. Splitting an open
gap X | Y inserts N P, giving X N P Y; the gaps X | N and N | P are open and P | Y is closed.
Only roles are kept here: 'P', 'Z', 'N'.
"""
from math import gcd
from typing import Dict, List, Tuple

START = ('P', 'Z', 'N')
Roles = Tuple[str, ...]


def open_gaps(z: Roles) -> List[int]:
    """Insertion indices of open gaps inside the sector."""
    return [g for g in range(2, len(z)) if z[g - 1] in ('Z', 'N')]


def split(z: Roles, g: int) -> Roles:
    return z[:g] + ('N', 'P') + z[g:]


def _matches(z: Roles) -> Dict[int, int]:
    """Index of each closing P -> index of its opening N (N opens, P closes), inside the sector."""
    stack, match = [], {}
    for i in range(2, len(z) - 1):
        if z[i] == 'N':
            stack.append(i)
        else:
            match[i] = stack.pop()
    return match


def reconstruct(z: Roles) -> Dict[str, int]:
    """Path from the root ('' root, 'L', 'R') -> insertion index of each open gap, from signs alone."""
    match = _matches(z)
    leaves = {}

    def rec(lo: int, hi: int, path: str) -> None:
        if lo == hi:
            leaves[path] = lo
            return
        p = hi - 1
        q = match[p]
        rec(lo, q, path + 'L')
        rec(q + 1, p, path + 'R')
    rec(2, len(z) - 1, '')
    return leaves


def route_counts(z: Roles) -> Dict[str, Tuple[int, int]]:
    """(a, b) for each open gap: routes to the walls from its left and right ends, read from the
    contact graph that the signs determine. Each N contacts both ends of the gap it split (its left
    end is the nearest enclosing N, or Z); its P contacts the old right end, the symbol after the P."""
    match = _matches(z)
    opener_to_closer = {q: p for p, q in match.items()}
    enclosing, stack = {}, []
    for i in range(2, len(z) - 1):
        if z[i] == 'N':
            enclosing[i] = stack[-1] if stack else 1
            stack.append(i)
        else:
            stack.pop()
    edges = {}
    for q, p in opener_to_closer.items():
        edges[q] = (enclosing[q], p + 1)
        edges[p] = (p + 1,)
    memo = {1: 1, len(z) - 1: 1}

    def routes(i: int) -> int:
        if i not in memo:
            memo[i] = sum(routes(j) for j in edges[i])
        return memo[i]
    return {path: (routes(g - 1), routes(g)) for path, g in reconstruct(z).items()}


def moves(path: str) -> Tuple[int, int]:
    """L(a, b) = (a, a + b), R(a, b) = (a + b, b), from (1, 1)."""
    a, b = 1, 1
    for c in path:
        if c == 'L':
            b = a + b
        else:
            a = a + b
    return a, b


def records_after(k: int) -> Dict[Roles, int]:
    """Every sign record after k splits, with the number of dated schedules that give it."""
    out = {START: 1}
    for _ in range(k):
        nxt = {}
        for z, c in out.items():
            for g in open_gaps(z):
                y = split(z, g)
                nxt[y] = nxt.get(y, 0) + c
        out = nxt
    return out


def distinct_subsequence_counts(path: str) -> Tuple[int, int, int]:
    """(1 + distinct nonempty subsequences ending in R, the same for L, all distinct subsequences incl. empty)."""
    subs = {''}
    for c in path:
        subs |= {s + c for s in subs}
    end_r = sum(1 for s in subs if s.endswith('R'))
    end_l = sum(1 for s in subs if s.endswith('L'))
    return 1 + end_r, 1 + end_l, len(subs)


def signed_counts_brute(path: str, s: int) -> Tuple[int, int]:
    """Weighted occurrences of alternating subsequences (no two equal letters in a row), each L weighted by s:
    (1 + total ending in R, 1 + total ending in L)."""
    n = len(path)
    a, b = 1, 1
    for mask in range(1, 1 << n):
        idx = [i for i in range(n) if mask >> i & 1]
        letters = [path[i] for i in idx]
        if any(x == y for x, y in zip(letters, letters[1:])):
            continue
        weight = s ** letters.count('L')
        if letters[-1] == 'R':
            a += weight
        else:
            b += weight
    return a, b


def signed_block(s: int, j: int) -> Tuple[int, int]:
    """(a, b) after j blocks L R, by the matrix [[1+s, 1], [s, 1]] acting on (1, 1)."""
    a, b = 1, 1
    for _ in range(j):
        a, b = (1 + s) * a + b, s * a + b
    return a, b


def euler_totient(n: int) -> int:
    return sum(1 for k in range(1, n + 1) if gcd(k, n) == 1)
