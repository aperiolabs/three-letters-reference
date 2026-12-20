"""Reference code for "Three Letters I · Relations before numbers" (Aperio Labs).

Pure Python, standard library only. Every function implements a definition or a
statement in the paper; verify.py checks the finite cases described in its output.
"""
from .grammar import (SEED, depth, is_legal, defects, traps, is_clean, boxes, run_lengths, sites,
                      positive_gaps, negative_gaps, insert_pair, children, parent, dumont_code)
from .placement import (FORWARD, BACKWARD, uniform_child, nearest_first, nearest_first_fast,
                        designated_starts)

__version__ = "1.0.0"
