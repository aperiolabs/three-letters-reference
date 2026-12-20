"""Check finite results for "Three Letters I · Relations before numbers".

python verify.py          quick: words through 5 births (short run)
python verify.py --full   the paper's ranges: words through 6 births, S states through 7 births

Each line names the section, the statement checked and the range. Exit status 0 means all passed.
"""
import argparse
import random
import sys
import time
from collections import Counter
from decimal import Decimal, getcontext
from fractions import Fraction as Q
from itertools import permutations
from math import factorial, gcd

from three_letters.grammar import (SEED, census, children, children_by_brute_force, defects, depth, dumont_code,
                                   insert_pair, is_clean, is_legal, iter_layer, layer, negative_gaps, parent,
                                   positive_gaps, run_lengths, sites, traps)
from three_letters.placement import (BACKWARD, FORWARD, PUBLIC_TIE_RULES, child_slots, designated_starts,
                                     nearest_first, nearest_first_fast, nearest_first_inplace)
from three_letters.trees import defects_from_clean_test, stayed_clean, tree_and_order, word_from_tree_and_order
from three_letters import exact, constants, sector

RESULTS = []


def report(section, claim, ok, detail=''):
    RESULTS.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}  {section:6s} {claim}" + (f"  [{detail}]" if detail else ''), flush=True)


def word_str(w):
    return '(' + ', '.join('0' if x == 0 else f'{x:+d}' for x in w) + ')'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--full', action='store_true')
    args = ap.parse_args()
    D = 6 if args.full else 5          # deepest layer enumerated
    P = 5 if args.full else 4          # deepest parent layer for search checks
    t0 = time.time()
    layers = [layer(n) for n in range(min(D, 5) + 1)]

    # ---------------------------------------------------------------- §1 and §2: the exhibits
    par = (1, 0, -2, 2, -1)
    kids = children(par)
    starts = {f: [nearest_first(par, s, f) for s in range(7)] for f in (FORWARD, BACKWARD)}
    report('§1', 'parent (+1,0,-2,+2,-1): 12 legal children, 1 clean, 4 trap-free',
           (len(kids), sum(is_clean(c) for c in kids), sum(not traps(c) for c in kids)) == (12, 1, 4))
    report('§1', 'start 3 gives (+1,0,-3,+3,-2,+2,-1); start 4 gives (+1,0,-2,-3,+3,+2,-1); both tie orders',
           all(starts[f][3] == (1, 0, -3, 3, -2, 2, -1) and starts[f][4] == (1, 0, -2, -3, 3, 2, -1) for f in starts))
    report('§1', 'no start reaches a trap-free child, either tie order',
           all(traps(c) for f in starts for c in starts[f]))
    c = nearest_first((2, 1, 0, 4, 3, -1, -4, -3, -2), 8, FORWARD)
    report('§4.2', 'start 8 on (+2,+1,0,+4,+3,-1,-4,-3,-2): traps {4,3} become {5}; label 4 healed',
           traps((2, 1, 0, 4, 3, -1, -4, -3, -2)) == {3, 4} and traps(c) == {5} and 4 not in defects(c))
    first = [nearest_first(SEED, s, FORWARD) for s in range(3)]
    report('§2', 'first birth: starts 0 and 2 give (+1,0,-1), start 1 gives (-1,+1,0); clean 2/3 under S, 1/2 under U',
           first == [(1, 0, -1), (-1, 1, 0), (1, 0, -1)]
           and Q(sum(is_clean(c) for c in first), 3) == Q(2, 3)
           and Q(sum(is_clean(c) for c in children(SEED)), 2) == Q(1, 2))

    # ---------------------------------------------------------------- §3.1 children, census, ancestry
    ok = all(sorted(children(w)) == sorted(children_by_brute_force(w)) for n in range(4) for w in layers[n])
    report('§3.1', 'gap construction = every legal placement (brute force over all slot pairs)', ok, 'parents through 3 births')
    ok = all(len(set(children(w))) == (depth(w) + 1) * (depth(w) + 2) and all(parent(c) == w for c in children(w))
             for n in range(min(D, 5)) for w in layers[n])
    report('§3.1', 'before birth m each legal word has m(m+1) distinct legal children; deleting the newest pair recovers it',
           ok, f'parents through {min(D, 5) - 1} births')
    counts = [len(layers[n]) for n in range(min(D, 5) + 1)]
    if D == 6:
        counts.append(sum(1 for _ in iter_layer(6)))
    report('§3.1', 'census n!(n+1)!: ' + ', '.join(map(str, counts)), counts == [census(n) for n in range(D + 1)])

    # ---------------------------------------------------------------- §3.2 tree and order
    ok = True
    for n in range(1, 6):
        seen = set()
        for w in layers[n]:
            t, o = tree_and_order(w)
            ok &= word_from_tree_and_order(t, o) == w and defects_from_clean_test(t, o) == defects(w)
            ok &= stayed_clean(w) == (o == tuple(range(n + 1)))
            seen.add((t, o))
        ok &= len(seen) == factorial(n) * factorial(n + 1)
    report('§3.2', 'tree and order: bijection, every (tree, order) once, clean test a < M(b), '
                   'stayed clean <=> increasing terminator order', ok, 'through 5 births')

    # ---------------------------------------------------------------- §3.3 transitions
    ok = True
    for n in range(P):
        for w in layers[n]:
            d = len(defects(w))
            ch = Counter(len(defects(c)) - d for c in children(w))
            down, stay, up = exact.transition_counts(n + 1, d)
            ok &= ch == Counter({k: v for k, v in ((-1, down), (0, stay), (1, up)) if v})
    report('§3.3', 'defect changes -1, 0, +1 in d², m+2d(m-d), (m-d)² children', ok,
           f'{sum(len(layers[n]) for n in range(P))} parents')

    # ---------------------------------------------------------------- §3.4 Dumont and Genocchi
    def dumont_first_kind(n):
        out = set()
        for p in permutations(range(1, 2 * n + 1)):
            if all((p[i] % 2 == 0 and i < 2 * n - 1 and p[i] > p[i + 1]) or
                   (p[i] % 2 == 1 and (i == 2 * n - 1 or p[i] < p[i + 1])) for i in range(2 * n)):
                out.add(p)
        return out
    ok = True
    for n in range(1, 5):
        codes = [dumont_code(w) for w in layers[n] if is_clean(w)]
        ok &= all(cd[-1] == 2 * n + 1 for cd in codes) and {cd[:-1] for cd in codes} == dumont_first_kind(n)
    T = exact.clean_counts(400)
    enum_clean = [sum(is_clean(w) for w in layers[n]) for n in range(min(D, 5) + 1)]
    ok &= enum_clean == T[:len(enum_clean)] and T[:7] == [1, 1, 3, 17, 155, 2073, 38227]
    ok &= all(T[n] == exact.genocchi_from_bernoulli(n) for n in range(60))
    report('§3.4', 'clean words = Dumont permutations of the first kind (code ends in 2n+1); '
                   'T_n = 1, 1, 3, 17, 155, 2073, 38227 = 2(4^(n+1)-1)|B_(2n+2)|', ok,
           'Dumont class through n = 4; Bernoulli relation n < 60')

    # ---------------------------------------------------------------- §4.1 the lemma
    ok_interior = True
    for n in range(P + 1):
        for w in layers[n]:
            m = n + 1
            for c in children(w):
                i = c.index(-m)
                if 0 < i < len(c) - 1:
                    ok_interior &= m in traps(c)
    report('§4.1', 'every interior newborn negative is a trap, in every legal child', ok_interior,
           f'parents through {P} births')
    requests = escapes = 0
    for n in range(P + 1):
        for w in layers[n]:
            if traps(w):
                sl = child_slots(w)
                for f in (FORWARD, BACKWARD):
                    for s in range(len(w) + 2):
                        requests += 1
                        escapes += not traps(nearest_first(w, s, f, sl))
    report('§4.1', f'no nearest-first move leaves the trapped class: {requests:,} requests, both tie orders',
           escapes == 0 and (not args.full or requests == 1962288), f'trapped parents through {P} births')
    # For each depth limit, count all state-request pairs, those from trapped
    # parents, then forward and backward resolutions where a genuine tie occurs.
    expected = {
        "defect parity": ((3048, 2392, 31, 34), (29074, 26858, 266, 261)),
        "site parity":   ((3048, 2372, 27, 38), (29048, 26721, 289, 238)),
        "trap parity":   ((3048, 2456, 23, 42), (29087, 27182, 182, 345)),
    }
    for name, rule in PUBLIC_TIE_RULES.items():
        from_trap = forward = backward = 0
        states, steps, esc = {SEED}, 0, 0
        for n in range(P + 1):
            nxt = set()
            for w in states:
                sl = child_slots(w)
                for s in range(len(w) + 2):
                    c = nearest_first(w, s, rule, sl)
                    steps += 1
                    trapped = bool(traps(w))
                    from_trap += trapped
                    esc += trapped and not traps(c)
                    cf = nearest_first(w, s, FORWARD, sl)
                    cb = nearest_first(w, s, BACKWARD, sl)
                    if cf != cb:
                        forward += c == cf
                        backward += c == cb
                    nxt.add(c)
            states = nxt
        report('§4.1', f'tie rule that reads the record ({name}): no escape in {steps:,} reachable transitions',
               esc == 0 and (steps, from_trap, forward, backward) == expected[name][int(args.full)],
               f'children through {P + 1} births, {from_trap:,} from trapped parents, ties F/B {forward}/{backward}')
    agree = 0
    for n in range(P + 1):
        for w in layers[n]:
            sl = child_slots(w)
            for f in (FORWARD, BACKWARD):
                for s in range(len(w) + 2):
                    want = nearest_first(w, s, f, sl)
                    trial = list(w)
                    nearest_first_inplace(trial, s, f)
                    agree += not (want == nearest_first_fast(w, s, f) == tuple(trial))
    report('§2', 'both fast forms (including the in-place simulator) = the definition, every start, both tie orders',
           agree == 0, f'all parents through {P} births')

    # ---------------------------------------------------------------- §4.2 Theorem S
    bad = 0; designated = repairs = 0
    for n in range(P + 1):
        for w in layers[n]:
            m = n + 1
            D0 = defects(w)
            for x, s in designated_starts(w):
                for f in (FORWARD, BACKWARD):
                    c = nearest_first(w, s, f)
                    designated += 1
                    bad += c != w[:x + 1] + (-m, m) + w[x + 1:] or m not in traps(c)
                    if w[x] < 0 and -w[x] in D0:
                        repairs += 1
                        bad += -w[x] in defects(c)
    report('§4.2', f'the n designated requests give X,-m,+m,Y with -m trapped; a defective X is repaired '
                   f'({designated:,} requests, {repairs:,} repairs)', bad == 0, f'parents through {P} births')
    NS = 7 if args.full else 6
    ok = True; rows = []
    for f in (FORWARD, BACKWARD):
        dist = {SEED: Q(1)}
        for N in range(1, NS + 1):
            nxt = {}
            for w, p in dist.items():
                L = len(w) + 2
                for s in range(L):
                    c = nearest_first_fast(w, s, f)
                    nxt[c] = nxt.get(c, 0) + p / L
            dist = nxt
            free = sum(p for w, p in dist.items() if not traps(w))
            ok &= free <= exact.trap_free_bound(N)
            if N == 7:
                ok &= free == {FORWARD: Q(7333, 2027025), BACKWARD: Q(1349, 225225)}[f]
                ok &= exact.trap_free_bound(N) == Q(64, 715)
        rows.append(str(free))
    report('§4.2', f'Pr_S(no trap at depth N) <= prod (n+3)/(2n+3): at N = {NS}, {rows[0]} and {rows[1]} '
                   f'against {exact.trap_free_bound(NS)}', ok, 'both constant tie orders, exact')

    # ---------------------------------------------------------------- §4.3 Theorem U, §4.3 repair laws, §5.1 sites, §5.3 runs
    def population(n, words):
        st = dict(N=0, trap=Counter(), de=Counter(), dfl=Counter(), Q=0, Qfree=0, K=Counter(), odd=Counter(),
                  F=Counter(), lengths=Counter())
        for w in words:
            st['N'] += 1
            tr = traps(w); df = defects(w)
            st['Q'] += len(tr); st['Qfree'] += not tr
            for k in tr:
                st['trap'][k] += 1
            for k in df:
                st['dfl'][k] += 1
            for i, x in enumerate(w):
                if x < 0 and -x in df and (i == 0 or w[i - 1] <= 0):
                    st['de'][-x] += 1
            st['K'][sites(w)] += 1
            h = run_lengths(w)
            st['odd'][sum(v % 2 for v in h)] += 1
            st['lengths'].update(h)
        # Exact histogram before evaluation, so denominators are handled only once
        # per length. Seven distinct evaluation points determine degrees <= 6.
        for z in (Q(0), Q(1, 2), Q(3, 2), Q(-1), Q(3), Q(1), Q(-2)):
            st['F'][z] = sum(total * z ** v for v, total in st['lengths'].items())
        return st
    ok_trap = ok_mean = ok_sites = ok_runs = ok_def = True
    for n in range(1, D + 1):
        st = population(n, layers[n] if n <= 5 else iter_layer(6))
        N = st['N']
        ok_trap &= all(Q(st['trap'][k], N) == exact.p_trap(k, n) for k in range(1, n + 1))
        if n >= 2:
            ok_trap &= all(Q(st['de'][k], N) == exact.p_defective_empty_box(k, n) for k in range(1, n + 1))
        ok_mean &= Q(st['Q'], N) == exact.mean_traps(n)
        ok_def &= all(Q(st['dfl'][k], N) == exact.p_defect(k, n) for k in range(1, n + 1))
        ok_sites &= all(Q(st['K'][k], N) == exact.p_sites(n, k) for k in range(n + 1))
        mk = sum(Q(k * v, N) for k, v in st['K'].items())
        vk = sum(Q(k * k * v, N) for k, v in st['K'].items()) - mk ** 2
        ok_sites &= mk == Q(n, 2) and vk == Q(n + 2, 12)
        ok_runs &= all(st['F'][z] / N == exact.run_generating_function(n, z) == exact.run_generating_function_recurrence(n, z)
                       for z in st['F'])
        mo = sum(Q(k * v, N) for k, v in st['odd'].items())
        vo = sum(Q(k * k * v, N) for k, v in st['odd'].items()) - mo ** 2
        if n >= 2:
            ok_runs &= mo == Q(n + 1, 3)
        if n >= 4:
            ok_runs &= vo == Q(8 * (n + 1), 45)
        if n == 1:
            ok_runs &= mo == 1
        tf = st['Qfree']
    report('§4.3', 'Pr_U(-k trapped at depth n) = k²(k-1)/(n²(n+1)); defective with empty box = k²(k-1)/((n-1)n(n+1))',
           ok_trap, f'every word through {D} births')
    report('§4.3', 'E_U Q_n = (n-1)(3n+2)/(12n)', ok_mean, f'through {D} births')
    report('§4.3', 'Pr_U(-k defective at depth n) = k²/(n(n+1)); hence E_U D_n = (2n+1)/6', ok_def and all(
        sum(exact.p_defect(k, n) for k in range(1, n + 1)) == exact.mean_defects(n) for n in range(1, 40)),
           f'through {D} births')
    report('§5.1', 'Pr_U(K_n = k) = A(n+1, k)/(n+1)!, mean n/2, variance (n+2)/12', ok_sites, f'through {D} births')
    report('§5.3', 'E_U sum z^h = (n+1)/(2-z) + (1-z)/(2-z) z(z+1)...(z+n-1)/n!; odd boxes: mean (n+1)/3 (n >= 2), '
                   'variance 8(n+1)/45 (n >= 4)', ok_runs, f'z = 0, 1/2, 3/2, -1, 3, 1, -2; through {D} births')
    tf_counts = [sum(1 for w in layers[n] if not traps(w)) for n in range(1, 6)]
    report('§4.3', 'trap-free words under U: ' + ', '.join(f'{v:,}' for v in tf_counts) + (f', {tf:,}' if D == 6 else ''),
           tf_counts == [2, 8, 60, 724, 12812] and (D < 6 or tf == 312660), f'depths 1–{D}')

    ok = True
    for n in range(P):
        for w in layers[n]:
            d = len(defects(w))
            if d:
                ch = [len(defects(c)) for c in children(w)]
                ok &= min(ch) == d - 1
    report('§4.3', 'from d > 0 defects the shortest route to clean has exactly d births', ok,
           f'every defective word through {P - 1} births')
    ok = True
    for k in range(1, 5):
        born = Q(sum(k in defects(w) for w in layers[k]), len(layers[k]))
        ok &= born == exact.p_defect_born(k)
        for n in range(k, 6):
            base = [w for w in layers[n] if k in defects(tuple(x for x in w if abs(x) <= k))]
            ok &= Q(sum(k in defects(w) for w in base), len(base)) == exact.p_defect_survives(k, n)
    report('§4.3', 'a defect is born with probability k/(k+1) and survives to depth n with probability k(k+1)/(n(n+1))',
           ok, 'k <= 4, n <= 5')

    # ---------------------------------------------------------------- §5.1 permanence of sites
    ok = all(sites(c) >= sites(w) for n in range(P + 1) for w in layers[n] for c in children(w))
    report('§5.1', 'no birth lowers the number of sites', ok, f'every legal transition from parents through {P} births')

    # ---------------------------------------------------------------- §5.2 what a repaired population remembers
    cl = sorted(w for w in layers[2] if is_clean(w))
    rows = {w: (not stayed_clean(w), sum(h % 2 for h in run_lengths(w))) for w in cl}
    expect = {(2, 1, 0, -1, -2): (False, 0), (1, 0, 2, -1, -2): (False, 2), (-1, 2, 1, 0, -2): (True, 0)}
    odd_all = Q(sum(v[1] for v in rows.values()), 3 * len(rows))
    odd_cont = Q(sum(v[1] for v in rows.values() if not v[0]), 3 * sum(1 for v in rows.values() if not v[0]))
    report('§5.2', 'clean records at depth 2 and their odd boxes; 2/9 among clean endpoints, 1/3 among histories clean throughout',
           rows == expect and odd_all == Q(2, 9) and odd_cont == Q(1, 3))

    # ---------------------------------------------------------------- §5.4 two ways a mark can fade
    def locked(w, t):
        i = w.index(t)
        return i == 0 or w[i - 1] > 0
    ok = True; cases = 0
    for k in range(1, 4):
        for w in layers[k]:
            fronts = [w[i] for i in range(1, len(w)) if w[i] > 0 and w[i - 1] <= 0]
            for t in fronts:
                live = {w: 1}
                for n in range(k + 1, 6):
                    nxt = Counter()
                    for u, c in live.items():
                        for ch in children(u):
                            if not locked(ch, t):
                                nxt[ch] += c
                    live = nxt
                    total = factorial(n) * factorial(n + 1) // (factorial(k) * factorial(k + 1))
                    ok &= Q(sum(live.values()), total) == Q(k, n)
                    cases += 1
    report('§5.4', 'under U a tag at a site front, written at depth k, survives to depth n with probability k/n, '
                   'whatever the starting word', ok, f'{cases} (word, tag, n) cases, k <= 3, n <= 5')
    ok = True; cases = 0
    for n in range(1, P + 1):
        for w in layers[n]:
            h_before = {}
            run_before, run = 0, 0
            for i, x in enumerate(w):
                if x > 0:
                    if run == 0 and i > 0 and w[i - 1] <= 0:
                        h_before[x] = run_before
                    run += 1
                else:
                    run_before, run = run, 0
            for t, h in h_before.items():
                for f in (FORWARD, BACKWARD):
                    hits = sum(locked(nearest_first_fast(w, s, f), t) for s in range(len(w) + 2))
                    ok &= Q(hits, len(w) + 2) == exact.s_tag_hazard(h, n)
                    cases += 1
    ex = {}
    for w in layers[2]:
        if run_lengths(w) in ((1, 0, 1), (1, 1, 0)):
            t = [x for x in w if x > 0][-1]
            ex.setdefault(run_lengths(w), set()).add(Q(sum(locked(nearest_first_fast(w, s, FORWARD), t) for s in range(7)), 7))
    report('§5.4', 'under S the next-birth chance of locking a tag is (1+h)/(2n+3), h the preceding box; '
                   'run lengths (1,0,1) and (1,1,0) give 1/7 and 2/7', ok and ex.get((1, 0, 1)) == {Q(1, 7)}
           and ex.get((1, 1, 0)) == {Q(2, 7)}, f'{cases} (word, tag, tie) cases through {P} births')

    # ---------------------------------------------------------------- §6 e and pi
    ok = all(Q(sum(stayed_clean(w) for w in layers[n]), len(layers[n])) == Q(1, factorial(n + 1)) for n in range(6))
    s = constants.expected_first_defect_birth(40)
    getcontext().prec = 60
    e = sum(Decimal(1) / Decimal(factorial(k)) for k in range(60))
    ok &= abs(Decimal(s.numerator) / Decimal(s.denominator) - (e - 1)) < Decimal(10) ** -40
    report('§6.1', 'Pr_U(clean through n) = 1/(n+1)!, so E tau = e - 1 (successful births e - 2, records through the first defect e)',
           ok, 'enumeration through 5 births')
    pi = constants.pi_decimal(80)
    ok = all(abs(constants.persistence_reading(n, T) - constants.persistence_reading_closed_form(n, pi)) < Decimal(10) ** -50
             for n in range(1, 41))
    r40, r364 = constants.persistence_reading(40, T), constants.persistence_reading(364, T)
    ok &= f'{r40:.5f}' == '3.12214' and f'{r364:.5f}' == '3.13944'
    corr = [constants.persistence_reading(n, T) * (Decimal(2 * n + 1) / Decimal(2 * n)).sqrt() - pi for n in (5, 10, 20)]
    ok &= all(c > 0 for c in corr)
    report('§6.2', f'2 sqrt(b_n/a_n) = pi sqrt(2n/(2n+1)) sqrt(H_n/H_(n+1)); {r40:.5f} at n = 40, {r364:.5f} at n = 364; '
                   f'the corrected reading exceeds pi', ok, f'excess {float(corr[0]):.2e}, {float(corr[1]):.2e}, {float(corr[2]):.2e} at n = 5, 10, 20')
    ok = all(abs(Decimal(Q(constants.clean_share(n + 1, T) / constants.clean_share(n, T)).numerator)
                 / Decimal(Q(constants.clean_share(n + 1, T) / constants.clean_share(n, T)).denominator)
                 - constants.clean_ratio_closed_form(n, pi)) < Decimal(10) ** -40 for n in range(0, 60))
    r200 = constants.clean_share(201, T) / constants.clean_share(200, T)
    report('§6.2', f'p_(n+1)/p_n = (2n+4)(2n+3)H_(n+2)/(pi²(n+1)(n+2)H_(n+1)); {float(r200):.5f} at n = 200, '
                   f'limit 4/pi² = {float(4 / pi ** 2):.5f}', ok)

    # ---------------------------------------------------------------- §7 the additive tree
    ok = True
    recs = sector.records_after(7)
    ok &= len(recs) == 429 and sum(recs.values()) == factorial(7)
    trees_checked = 0
    for k in range(8):
        for z in sector.records_after(k):
            rc = sector.route_counts(z)
            leaves = sector.reconstruct(z)
            ok &= len(leaves) == k + 1 == len(sector.open_gaps(z))
            ok &= all(rc[p] == sector.moves(p) and gcd(*rc[p]) == 1 for p in rc)
            ok &= sum(Q(1, a * b) for a, b in rc.values()) == 1
            trees_checked += 1
    report('§7', 'sign records: 7! dated schedules give 429 records; reconstruction from signs; route counts '
                 '(a, a+b), (a+b, b); coprime; open gaps weigh 1/(ab) and sum to 1', ok and trees_checked == 626,
           f'{trees_checked} trees, up to 7 splits')
    depth_max = 12
    pairs = {}
    largest = []
    frontier = ['']
    for g in range(depth_max + 1):
        for p in frontier:
            pairs.setdefault(sector.moves(p), []).append(p)
        largest.append(max(max(sector.moves(p)) for p in frontier))
        frontier = [p + c for p in frontier for c in 'LR']
    ok = all(len(v) == 1 for v in pairs.values())
    ok &= all((a, b) in pairs for a in range(1, 15) for b in range(1, 15) if gcd(a, b) == 1 and a + b <= depth_max + 2)
    ok &= all(sum(1 for (a, b) in pairs if a + b == n) == sector.euler_totient(n) for n in range(2, depth_max + 3))
    two_term = [1, 1]
    while len(two_term) < 2 * depth_max + 4:
        two_term.append(two_term[-1] + two_term[-2])
    ok &= all(largest[g] == two_term[g + 1] for g in range(depth_max + 1))
    report('§7', 'every coprime pair once; Euler totient many paths reach a+b = n; the largest entry at depth g is '
                 'the (g+2)-th term of 1, 1, 2, 3, 5, ... (each the sum of the two before)', ok, f'depth <= {depth_max}')
    ok = True
    for length in range(0, 11):
        for bits in range(1 << length):
            p = ''.join('L' if bits >> i & 1 else 'R' for i in range(length))
            a, b, tot = sector.distinct_subsequence_counts(p)
            ok &= (a, b) == sector.moves(p) and tot == a + b - 1
    report('§7', 'a = 1 + distinct nonempty subsequences ending in R, b likewise for L, a+b-1 distinct subsequences in all '
                 '(the link found by Żak)', ok, 'every path of length <= 10')
    ok = True
    for s in (-1, 0, 1):
        for j in range(0, 6):
            ok &= sector.signed_counts_brute('LR' * j, s) == sector.signed_block(s, j)
    ok &= sector.signed_block(-1, 3) == (-1, -1) and sector.signed_block(-1, 6) == (1, 1)
    ok &= all(sector.signed_block(0, j) == (j + 1, 1) for j in range(10))
    ok &= all(sector.signed_block(1, j) == (two_term[2 * j + 1], two_term[2 * j]) for j in range(8))
    report('§7', 'signed reading: one LR block acts by [[1+s, 1], [s, 1]]; s = -1 returns after six blocks, '
                 's = 0 gives (j+1, 1), s = 1 gives every second term of 1, 1, 2, 3, 5, ...', ok, 'brute force for j <= 5')

    print(f"\n{sum(RESULTS)} of {len(RESULTS)} checks passed in {time.time() - t0:.0f} s ({'full' if args.full else 'quick'} mode).")
    return 0 if all(RESULTS) else 1


if __name__ == '__main__':
    sys.exit(main())
