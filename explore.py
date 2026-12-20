"""A first walk through Three Letters I. Run python3 explore.py beside verify.py."""
from collections import defaultdict

from three_letters import constants, exact, grammar, placement, sector, trees

SYMBOL = {"P": "+", "Z": "0", "N": "-"}


def roles(word):
    """Discard birth dates and pair labels before counting routes."""
    return tuple("P" if x > 0 else "N" if x < 0 else "Z" for x in word)


def first_trap():
    frame = grammar.insert_pair(grammar.SEED, 0, 1)  # +1 0 -1
    return grammar.insert_pair(frame, 2, 2)          # +1 0 -2 +2 -1


def step(word, turn):
    """Use the gap on the indicated side of the only trap, within section 7."""
    (label,) = grammar.traps(word)
    gap = word.index(-label) + {"L": 0, "R": 1}[turn]
    return grammar.insert_pair(word, gap, gap)


def read_pair(z):
    """Read counts at the two older contacts of the trap from signs alone."""
    # In this family a trap is an N preceded by Z or N and followed by P.
    (i,) = (j for j in range(2, len(z) - 1)
            if z[j] == "N" and z[j - 1] != "P" and z[j + 1] == "P")
    by_gap = {g: path for path, g in sector.reconstruct(z).items()}
    counts = sector.route_counts(z)
    # The outer counts of the two adjacent gaps are the two contact counts.
    a, total = counts[by_gap[i]]
    same_total, b = counts[by_gap[i + 1]]
    assert total == same_total == a + b
    return a, b


def pair(path):
    word = first_trap()
    for turn in path:
        word = step(word, turn)
    return read_pair(roles(word))


def show_gaps():
    print("1. One trap, two possible splits in the restricted family (sections 1 and 7)")
    print("Start with 0. Insert a + and a - at each birth, keeping the old order.")
    print("Every + must have an older symbol immediately to its right.")
    print("Begin with +1 0 -1. Insert -2 +2 between 0 and -1.")
    print("The -2 is trapped. Its left neighbor is nonpositive and it faces its mate.")
    print("Split only the gap just before (L) or after (R) the current trap.")
    print("Both moves transfer the trap. Only R repairs the old defect.")
    root = first_trap()
    children = grammar.children(root)
    free = sum(not grammar.traps(c) for c in children)
    reached = sum(not grammar.traps(placement.nearest_first(root, s, tie))
                  for s in range(len(root) + 2)
                  for tie in (placement.FORWARD, placement.BACKWARD))
    print(f"  All legal children   {free} of {len(children)} trap-free")
    print(f"  Nearest-first        {reached} trap-free across 7 starts and both tie orders")
    print()
    print("Erase the dates. Count one route at each wall (0 and the final -).")
    print("Each inserted - points to both old ends of its gap, its + only to the right.")
    print("Read the route counts of the two old ends at the current trap.")
    for turn, start in (("", None), ("L", 3), ("R", 4)):
        w = root if not turn else step(root, turn)
        if turn:
            assert w == placement.nearest_first(root, start)
        z = roles(w)
        signs = " ".join(SYMBOL[x] for x in z)
        label = f"{turn}, start {start}" if turn else "Root"
        print(f"  {label:12} {signs:15} {read_pair(z)}")
    print("From (a, b), the two choices give (a, a+b) and (a+b, b).")


def show_integers():
    print("\n2. Read the same pair two ways")
    print("Repeated L gives every positive integer in the second entry.")
    print("For signed integers, read the difference a-b.")
    print("  turns    all L     a-b      all R     a-b")
    for k in range(5):
        a, b = pair("L" * k)
        c, d = pair("R" * k)
        assert b == k + 1 and a - b == -k and c - d == k
        print(f"  {k:>3}      {(a, b)}    {a-b:>2}       {(c, d)}    {c-d:>2}")


def show_sums():
    print("\n3. Which sums have every possible positive split?")
    by_sum = defaultdict(list)
    paths = [""]
    while paths:
        path = paths.pop()
        a, b = pair(path)
        if a + b > 7:
            continue  # Each child has a strictly larger sum.
        by_sum[a + b].append((a, b))
        paths.extend((path + "L", path + "R"))

    for n in (5, 6, 7):
        pairs = sorted(by_sum[n])
        splits = "  ".join(f"{a}+{b}" for a, b in pairs)
        print(f"  {n}    {len(pairs)} of {n-1}    {splits}")
    print("Undo a turn by subtracting the smaller entry from the larger.")
    print("This preserves common factors and stops when the entries match.")
    print("A pair reaches (1, 1) exactly when its entries are coprime.")
    print("All n-1 splits appear exactly when n is prime.")


def show_growth():
    print("\n4. Alternate L and R")
    path = "LR" * 12
    larger = [max(pair(path[:k])) for k in range(len(path) + 1)]
    print("  Larger entry, starting at the root   ", *larger[:10])
    print(f"  After 24 turns, {larger[-1]}/{larger[-2]} = {larger[-1]/larger[-2]:.9f}")
    print("Each new entry is the sum of the two before it.")
    print("Successive ratios approach (1 + sqrt 5)/2.")


def show_uniform():
    print("\n5. A different experiment on all legal words")
    print("Keep the dates. Give every legal child equal probability at each birth.")
    print("A word is clean if each nonfinal - is followed by a younger symbol.")
    words = grammar.layer(2)
    clean = sum(map(grammar.is_clean, words))
    stayed = sum(map(trees.stayed_clean, words))
    print(f"  Birth 2    {clean} of {len(words)} clean now    {stayed} clean throughout")

    print("\nCount records from the seed through the first unclean word, inclusive.")
    print("The mean is 1 + P(clean through 0) + P(clean through 1) + ...")
    print("These partial sums approach e.")
    for terms in (4, 8, 12):
        mean = 1 + constants.expected_first_defect_birth(terms)
        print(f"  {terms:2} survival terms    {float(mean):.9f}")

    print("\nFor two consecutive records, let a = P(clean now | clean before)")
    print("and b = P(clean before | clean now).")
    print("The chosen reading 2 sqrt(b/a) approaches pi.")
    depths = (4, 40, 364)
    counts = exact.clean_counts(max(depths))
    for n in depths:
        print(f"  Birth {n:3}   {constants.persistence_reading(n, counts):.9f}")


if __name__ == "__main__":
    show_gaps()
    show_integers()
    show_sums()
    show_growth()
    show_uniform()
