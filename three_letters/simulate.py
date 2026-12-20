"""Finite measurements under S (§5.5): site density and the survival of front tags.

python -m three_letters.simulate --depth 16384 --histories 32 --seed 1

Each history grows from the seed by nearest-first placement with uniform starts and a fixed
tie order. At depth --tag-depth every site whose preceding box holds exactly one positive is
tagged by the positive at its front; a tag survives while that positive still has a
nonpositive predecessor. Reported: mean site density K/n and pooled tag survival divided
by tag_depth/n, at each power of two, for each tie order. Estimates at named depths only.
"""
import argparse
import math
import random

from .placement import BACKWARD, FORWARD, nearest_first_inplace


def site_density(w, n):
    return sum(1 for i in range(1, len(w)) if w[i] > 0 and w[i - 1] <= 0) / n


def tags_at(w):
    """Front positives of sites whose preceding box holds exactly one positive."""
    tags = []
    run_before, run = 0, 0
    for i, x in enumerate(w):
        if x > 0:
            if run == 0 and i > 0 and w[i - 1] <= 0 and run_before == 1:
                tags.append(x)
            run += 1
        else:
            run_before, run = run, 0
    return tags


def survivors(w, tags):
    pos = {x: i for i, x in enumerate(w) if x > 0}
    return sum(1 for t in tags if pos[t] > 0 and w[pos[t] - 1] <= 0)


def run_history(depth, tag_depth, tie, rng):
    w = [0]
    checkpoints = {2 ** k for k in range(1, int(math.log2(depth)) + 1)} | {tag_depth}
    dens, surv, tags = {}, {}, []
    for n in range(1, depth + 1):
        nearest_first_inplace(w, rng.randrange(len(w) + 2), tie)
        if n == tag_depth:
            tags = tags_at(w)
        if n in checkpoints:
            dens[n] = site_density(w, n)
            if n >= tag_depth and tags:
                surv[n] = (survivors(w, tags), len(tags))
    return dens, surv


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--depth', type=int, default=4096)
    ap.add_argument('--histories', type=int, default=32)
    ap.add_argument('--tag-depth', type=int, default=512)
    ap.add_argument('--seed', type=int, default=1)
    args = ap.parse_args()
    for name, tie in (('backward', BACKWARD), ('forward', FORWARD)):
        rng = random.Random(args.seed)            # the same seeds for both tie orders
        D, S = {}, {}
        for _ in range(args.histories):
            dens, surv = run_history(args.depth, args.tag_depth, tie, rng)
            for n, v in dens.items():
                D.setdefault(n, []).append(v)
            for n, st in surv.items():
                S.setdefault(n, []).append(st)
        print(f'ties {name}: {args.histories} histories')
        print('   depth   site density (mean ± s.e.)   tag survival / (tag depth / n) (± s.e.)')
        for n in sorted(D):
            v = D[n]
            m = sum(v) / len(v)
            se = (sum((x - m) ** 2 for x in v) / (len(v) - 1) / len(v)) ** 0.5 if len(v) > 1 else float('nan')
            ratio = ''
            if n in S:
                ratio = '{:.4f} ± {:.4f}'.format(*pooled_ratio(S[n], args.tag_depth / n))
            print(f'{n:8d}   {m:.6f} ± {se:.6f}            {ratio}')


def pooled_ratio(pairs, scale):
    """Pooled survival sum(s)/sum(t) divided by scale, with a standard error across histories
    (ratio estimator, delta method), so several tags in one history are not treated as independent."""
    H = len(pairs)
    S = sum(s for s, _ in pairs)
    T = sum(t for _, t in pairs)
    r = S / T
    if H < 2:
        return r / scale, float('nan')
    tbar = T / H
    resid = [s - r * t for s, t in pairs]
    var = sum(x * x for x in resid) / (H - 1) / (H * tbar * tbar)
    return r / scale, var ** 0.5 / scale


if __name__ == '__main__':
    main()
