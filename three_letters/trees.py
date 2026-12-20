"""A tree and an order (§3.2).

Each legal word with n births corresponds to an increasing tree on {0, ..., n} rooted at 0,
with vertex i > 0 a child of j when +i lies in box j, together with the order in which the
terminators 0, -1, ..., -n appear. Under U the two coordinates are independent and uniform.
"""
from typing import Tuple

from .grammar import Word, boxes, parent, is_clean

Tree = Tuple[int, ...]    # parent of vertex 1, 2, ..., n


def tree_and_order(w: Word) -> Tuple[Tree, Tuple[int, ...]]:
    n = (len(w) - 1) // 2
    par = [0] * (n + 1)
    order = []
    for j, run in boxes(w):
        order.append(j)
        for i in run:
            par[i] = j
    return tuple(par[1:]), tuple(order)


def word_from_tree_and_order(tree: Tree, order: Tuple[int, ...]) -> Word:
    n = len(tree)
    kids = {v: [] for v in range(n + 1)}
    for i, p in enumerate(tree, start=1):
        kids[p].append(i)
    w = []
    for j in order:
        w.extend(sorted(kids[j], reverse=True))
        w.append(-j if j else 0)
    return tuple(w)


def first_rank(tree: Tree, j: int) -> int:
    """M(j): the largest of j and its children, the rank of box j's first occurrence."""
    return max([j] + [i for i, p in enumerate(tree, start=1) if p == j])


def defects_from_clean_test(tree: Tree, order: Tuple[int, ...]) -> frozenset:
    """Consecutive boxes a, b fail the clean test exactly when a >= M(b) (a = 0 always passes)."""
    return frozenset(a for a, b in zip(order, order[1:]) if a and a >= first_rank(tree, b))


def stayed_clean(w: Word) -> bool:
    """Every record of the history, from the seed to w, is clean."""
    while True:
        if not is_clean(w):
            return False
        if len(w) == 1:
            return True
        w = parent(w)
