"""The two placement laws (§2).

U, uniform legal placement: every legal child has the same probability; equivalently the
positive's gap and the negative's gap are drawn independently and uniformly.

S, nearest-first placement: the child has L = len(w) + 2 slots, numbered 0..L-1.
A request names a slot for the new positive. Holding it fixed, the negative is tried at
cyclic offsets +r and -r, in an order set by a tie rule, for r = 1, 2, ...; the first
legal placement gives the child. If none exists, the positive advances one slot cyclically.
Only the search wraps; legality uses the linear word.
"""
from typing import Callable, Dict, List, Tuple, Union

from .grammar import Word, defects, insert_pair, negative_gaps, positive_gaps, sites, traps

FORWARD, BACKWARD = 1, -1
TieRule = Union[int, Callable[[Word, int, int], int]]


def uniform_child(w: Word, rng) -> Word:
    """U: independent uniform gaps for the positive and the negative."""
    return insert_pair(w, rng.choice(positive_gaps(w)), rng.choice(negative_gaps(w)))


def child_slots(w: Word) -> Dict[Tuple[int, int], Tuple[int, int]]:
    """(slot of +m, slot of -m) -> (gap of +m, gap of -m), for every legal child."""
    out = {}
    for gp in positive_gaps(w):
        for gn in negative_gaps(w):
            i = gp + 1 if gn <= gp else gp
            j = gn if gn <= gp else gn + 1
            out[(i, j)] = (gp, gn)
    return out


def nearest_first(w: Word, start: int, tie: TieRule = FORWARD, slots=None) -> Word:
    """S by its definition. `tie` is +1 (try +r first), -1 (try -r first), or a rule
    tie(w, i, r) -> +1 or -1 that may read the record, the slot i and the offset r."""
    size = len(w) + 2
    slots = child_slots(w) if slots is None else slots
    for a in range(size):
        i = (start + a) % size
        for r in range(1, size // 2 + 1):
            f = tie(w, i, r) if callable(tie) else tie
            for sign in (f, -f):
                hit = slots.get((i, (i + sign * r) % size))
                if hit is not None:
                    return insert_pair(w, *hit)
    raise ValueError("no legal child")


def _fast_gaps(w, start: int, tie: int) -> Tuple[int, int]:
    """Parent gaps (positive, negative) that nearest-first placement uses, for a constant tie order.
    Works on any sequence (tuple or list). Equal to nearest_first; verify.py checks this exhaustively."""
    n = len(w)
    size = n + 2
    for a in range(size):
        i = (start + a) % size
        g = i - 1
        if 0 <= g <= n - 1 and (g == 0 or w[g - 1] <= 0):
            return g, g                      # the slot just before the positive is legal at distance one
        if i <= n - 1 and (i == 0 or w[i - 1] <= 0):
            gn = i + 1
            while w[gn - 1] > 0:             # nearest legal gap to the right; the final gap always qualifies
                gn += 1
            jf, jt = gn + 1, size - 1        # nearest forward slot, and the terminal slot
            if jf == jt:
                return i, gn
            df = min(jf - i, size - (jf - i))
            dt = min(jt - i, size - (jt - i))
            if df != dt:
                return (i, gn) if df < dt else (i, n)
            jf_forward = (jf - i) <= size - (jf - i)
            return (i, gn) if (jf_forward == (tie == FORWARD)) else (i, n)
    raise ValueError("no legal child")


def nearest_first_fast(w: Word, start: int, tie: int = FORWARD) -> Word:
    """S for a constant tie order, without listing every child."""
    return insert_pair(w, *_fast_gaps(w, start, tie))


def nearest_first_inplace(w: List[int], start: int, tie: int = FORWARD) -> None:
    """S applied to a list in place (for long simulations)."""
    m = (len(w) - 1) // 2 + 1
    gp, gn = _fast_gaps(w, start, tie)
    if gp == gn:
        w[gp:gp] = [-m, m]
    elif gp > gn:
        w.insert(gp, m)
        w.insert(gn, -m)
    else:
        w.insert(gn, -m)
        w.insert(gp, m)


def designated_starts(w: Word) -> List[Tuple[int, int]]:
    """(index x of a nonfinal nonpositive X, request x + 2): the request one past the old index of X's successor Y.
    It gives X, -m, +m, Y (§4.2)."""
    return [(x, x + 2) for x in range(len(w) - 1) if w[x] <= 0]


# Three public examples. At a tie each reads the parent, with forward for even parity.
def tie_by_defects(w: Word, i: int, r: int) -> int:
    return FORWARD if len(defects(w)) % 2 == 0 else BACKWARD


def tie_by_sites(w: Word, i: int, r: int) -> int:
    return FORWARD if sites(w) % 2 == 0 else BACKWARD


def tie_by_traps(w: Word, i: int, r: int) -> int:
    return FORWARD if len(traps(w)) % 2 == 0 else BACKWARD


PUBLIC_TIE_RULES = {"defect parity": tie_by_defects, "site parity": tie_by_sites,
                    "trap parity": tie_by_traps}
