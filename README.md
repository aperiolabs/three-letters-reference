# Three Letters I · Relations before numbers

Reference code for the Aperio Labs paper of the same name: <https://aperiolabs.ai/wp-content/uploads/2026/12/three-letters-i.html>

By Aperio Labs, with AI collaborators Astra · Fable · Sol · Opus · Gemini Carbon

**Why do all four ordered positive splits of 5 appear, but only two of the five splits of 6?**

| Sum | Pairs found in the tree | Coverage |
|---|---|---|
| 5 | (1,4) · (2,3) · (3,2) · (4,1) | 4 of 4 |
| 6 | (1,5) · (5,1) | 2 of 5 |
| 7 | (1,6) · (2,5) · (3,4) · (4,3) · (5,2) · (6,1) | 6 of 6 |

For sums of at least 2, the numbers with complete coverage are exactly the primes. Here each split is an ordered pair of positive integers. In the restricted family below, the tree comes from two ways of moving a single trap in a growing string of signs.

## Try it

From the repository root, with Python 3 and the standard library, run

```sh
python explore.py
```

Start with `0`. Each birth inserts a pair `+` and `−` while preserving the order of the existing symbols. Every positive must immediately precede an older symbol. The numbers in `+1 0 −2 +2 −1` mark birth order and pairing. Here `−2` is trapped. It faces its mate and has a nonpositive neighbor on its left.

In §7, start with `+ 0 −` and work only between zero and the final negative. Split the gap by inserting `− +` together. This produces the opening example. Continue splitting open gaps by the same rule. To keep exactly one trap, split immediately before or after the current one. Either move makes the new negative the only trap. The two moves have different effects on the old negative.

| Move from the opening example | Signs after erasing birth labels | Old defect | Route counts |
|---|---|---|---|
| Parent | `+ 0 − + −` | Trapped | (1,1) |
| Left, start 3 | `+ 0 − + − + −` | Remains, now untrapped | (1,2) |
| Right, start 4 | `+ 0 − − + + −` | Repaired | (2,1) |

Give the two walls, zero and the final negative, one route each. Each new negative links to both ends of the gap it split. Its mate links to the old right end. If the ends had *a* and *b* routes, the new negative has *a + b*. The next split therefore reads **(*a*, *a + b*)** or **(*a + b*, *b*)**. The script reconstructs these counts from the signs.

These are the classical Calkin–Wilf moves. Across their entire tree, each positive coprime pair occurs once. A split (*k*, *n − k*) appears exactly when *k* and *n* are coprime. That explains the missing splits of 6. Reading the difference *a − b* gives every signed integer on the two outer branches. Alternating turns give the larger entries 1, 2, 3, 5, 8, …, each the sum of the two before, with successive ratios approaching (1 + √5)/2.

A record is clean when each negative that has a right neighbor is followed by a younger symbol.

**Two more questions use the full population.** With equal probability for every legal child, how many records do we see from the seed through the first defect, counting both? The mean is *e*. How does the chance of remaining clean compare with the chance of having come from a clean parent? For forward and backward conditional probabilities *a* and *b*, the reading 2√(*b*/*a*) tends to π (§6). The script shows both readings, with the counting conventions made explicit.

## Check the argument

Run `python check_one_trap.py` to test the link between §§1 and 7. It enumerates all restricted schedules through eight splits, compares the two moves with nearest-first placement, and checks the route counts on all paths through depth 12. These are finite checks. The paper gives the general argument.

For the paper’s main comparison of nearest-first and uniform placement, use the original checks below. The §5.5 simulation is separate.

## Run the checks

```
python verify.py          # words through 5 births: 38 checks in a few seconds
python verify.py --full   # the paper's ranges: words through 6 births, nearest-first states through 7 births
```

Each line gives PASS or FAIL, the paper section, the statement and the range checked. The exit status is 0 only when every check passes. On Python 3.12.16 the quick run took about 7 seconds and the full run about two minutes in one test environment. Runtime varies.

## Supplementary checks

Run `python -I -B verify_additions.py` separately. This standard-library script checks the run-length counterexample in §5.2, the identification with the insertion rule in Burstein, Josuat-Vergès and Stromquist, *New Dumont permutations*, §3, the descent-top coefficient for every defect set through depth four, the defect series, and the Stern counts in §7. It reports its own test ranges and is separate from the 38 checks above.

## Compare the first five follow-up depths of §5.5

```
python -m three_letters.simulate --depth 16384 --histories 256 --seed 1
```

This grows histories by nearest-first placement from uniformly drawn requests, once for each tie order with the same random seeds. At each power of two it prints the mean site density and the pooled survival of the original front tags, divided by its value under the uniform law. The paper’s chart came from a separate implementation. Compare the tag survival ratios from this command with the table below at the five depths from 1,024 to 16,384. For each tie order compute (simulation − chart) / sqrt(SE_simulation² + SE_chart²) using the displayed four-decimal estimates and standard errors. The largest absolute value across the ten comparisons is 1.67. The two tie orders share random requests within each implementation. The comparisons across ties and depths are correlated.

### Data behind the §5.5 chart

Pooled tag survival divided by 512/n, with one standard error across histories. The chart reports the original measurements from 256 histories per tie order. The command above performs a separate replication limited to depth 16,384.

| Depth | Backward ties | Forward ties |
|---:|---:|---:|
| 512 | 1.0000 ± 0.0000 | 1.0000 ± 0.0000 |
| 1024 | 0.9624 ± 0.0086 | 0.9620 ± 0.0086 |
| 2048 | 0.9025 ± 0.0143 | 0.8994 ± 0.0139 |
| 4096 | 0.8588 ± 0.0212 | 0.8555 ± 0.0205 |
| 8192 | 0.8693 ± 0.0314 | 0.8622 ± 0.0308 |
| 16384 | 0.9123 ± 0.0476 | 0.8979 ± 0.0460 |
| 32768 | 0.9984 ± 0.0675 | 0.9938 ± 0.0664 |
| 65536 | 1.0131 ± 0.0974 | 1.0135 ± 0.0997 |
| 131072 | 1.0426 ± 0.1417 | 1.0037 ± 0.1404 |

## Where each statement lives

| § | Statement | Code | Check in `verify.py` |
|---|---|---|---|
| 1 | A parent with 12 legal children, one clean and four trap-free; nearest-first placement reaches none of the four | `placement.nearest_first` | §1 |
| 2 | The grammar and its two laws; the first birth is clean with probability 2/3 under S and 1/2 under U | `grammar`, `placement` | §2 |
| 3.1 | *m*(*m*+1) legal children at birth *m*; *n*!(*n*+1)! words at depth *n* | `grammar.children`, `grammar.census` | §3.1 |
| 3.2 | A word is a tree and an order; the clean test *a* < *M*(*b*) | `trees` | §3.2 |
| 3.3 | One birth changes the number of defects by −1, 0 or +1 in *d*², *m*+2*d*(*m*−*d*) and (*m*−*d*)² children | `exact.transition_counts` | §3.3 |
| 3.4 | Clean words are Dumont permutations, counted by Genocchi numbers | `exact.clean_counts`, `grammar.dumont_code` | §3.4 |
| 4.1 | Nearest-first placement never leaves the trapped class, whatever the tie rule | `placement` | §4.1 |
| 4.2 | A designated request puts the new pair right after a nonpositive symbol: the newborn negative is trapped, and that symbol, if it was a defect, is repaired. The chance of staying trap-free is at most ∏(*n*+3)/(2*n*+3) | `placement.designated_starts`, `exact.trap_free_bound` | §4.2 |
| 4.3 | Under U, −*k* is trapped at depth *n* with probability *k*²(*k*−1)/(*n*²(*n*+1)); the shortest route from *d* defects to clean takes exactly *d* births | `exact` | §4.3 |
| 5.1 | The number of sites follows the Eulerian law, and no birth lowers it | `exact.p_sites`, `grammar.sites` | §5.1 |
| 5.2 | What a repaired population remembers: 2/9 against 1/3 | `trees.stayed_clean`, `grammar.run_lengths` | §5.2 |
| 5.3 | The run law | `exact.run_generating_function` | §5.3 |
| 5.4 | A tag fades as *k*/*n* under U and with hazard (1+*h*)/(2*n*+3) under S | `exact.s_tag_hazard` | §5.4 |
| 5.5 | Finite measurements under S | `simulate` | run it (above) |
| 6 | e and π from cleanliness | `constants` | §6.1, §6.2 |
| 7 | Addition recovered from signs: every coprime pair once, with weights 1/(*ab*) summing to 1 over the open gaps of any one record | `sector` | §7 |

## Words used in the code

- **Word**: a tuple of integers. 0 is the seed; +*m* and −*m* were born together at birth *m*.
- **Terminator**: a nonpositive symbol (0 or a negative). A legal word is a sequence of **boxes**, each a run of positives ending at a terminator.
- **Defect**: −*k* followed by a symbol of rank at most *k*, its own mate included. A final negative is exempt. A word without defects is **clean**.
- **Trap**: a defect whose predecessor is nonpositive.
- **Site**: a nonempty run of positives preceded by a nonpositive symbol.
- **U**: uniform legal placement. Every legal child of a word is equally likely.
- **S**: nearest-first placement. A request names a slot for the new positive; the negative is tried at offsets +*r* and −*r* around it, in the order a tie rule gives, and the first legal placement gives the child. If there is none, the positive moves on one slot. Tie rules may be constant or may read the word. The three record-dependent examples use defect, site and trap counts respectively. Each resolves a tie forward on even parity and backward on odd parity.

## Layout

```
three_letters/grammar.py     words, legality, defects, traps, boxes, sites, children, layers
three_letters/placement.py   the laws U and S, tie rules, designated requests
three_letters/trees.py       the tree and the order of a word
three_letters/exact.py       exact laws and classical numbers, in fractions
three_letters/constants.py   e and π, in exact and high-precision arithmetic
three_letters/sector.py      recovering addition from signs
three_letters/simulate.py    measurements under S
explore.py                   first walk through the arithmetic and growth readings
check_one_trap.py            one-trap schedules, paths and nearest-first moves
verify.py                    finite enumeration and identity checks
verify_additions.py          independent supplementary checks
```

## Credits

By Aperio Labs, with AI collaborators Astra · Fable · Sol · Opus · Gemini Carbon

- Gemini Carbon: deep research on the concept of a Unified Mathematical Generator
- Sol: a layer-deeper analysis of Gemini Carbon's work
- Astra, Opus and Fable: building the final structure

## License

MIT. See `LICENSE`. Copyright (c) 2026 Aperio Labs.

## Citation

Aperio Labs (2026). *Three Letters I · Relations before numbers.*
