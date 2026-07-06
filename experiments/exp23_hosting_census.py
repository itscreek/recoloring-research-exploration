"""exp23: hosting census — which satisfies-none multitrees can host the trap
gadgets (results06-09)?

For each spine (x,y) of each satisfies-none exemplar (9 at n=11, 238 at
n=12), compute the road profile and check the COMPRESSED (z-less) gadget
requirements:

  free pair : >=2 entry roads, >=2 exit roads of depth >=2
              (both members exit at depth 1 and must continue? no - depth 1
              suffices for the pair itself; traps need more)
  half(M=1) : a relay entry road of depth >=3 with a side-split at depth 0,
              plus src-exit-road depth >=2 (f parks at depth 0) and
              dst-exit-road depth >=3 (m/q at 2, dst at 1)
  half(M=0) : flw's entry road depth >=3 with side-split at depth 0,
              dst-exit-road depth >=3
  H         : a free pair + halves against BOTH orientations
              (M=1: relay road can be shared; M=0: both entry roads deep+split)

This is a NECESSARY-profile check for the KNOWN gadget designs (a negative
answer says these designs cannot be hosted; it does not preclude new
mechanisms).

usage: exp23_hosting_census.py
"""
from __future__ import annotations

from collections import Counter

from tools.orient import load_dot, merges, splits, spines
from tools.recolor import Recolorability


def road_profile(R: Recolorability, x: int, y: int):
    """Entry roads of x: maximal in-paths; each = (depth, side_split_depths).
    Exit roads of y: maximal out-paths; each = (depth, side_entrance_depths)."""
    entries = []
    for e0 in R.inn[x]:
        cells = [e0]
        while len(R.inn[cells[-1]]) == 1:
            cells.append(R.inn[cells[-1]][0])
        # cells[0] adjacent to x; splits: extra out-arcs on road cells
        side_splits = [d for d, c in enumerate(cells) if len(R.out[c]) >= 2]
        entries.append((len(cells), side_splits))
    exits = []
    for f0 in R.out[y]:
        cells = [f0]
        while len(R.out[cells[-1]]) == 1 and R.out[cells[-1]]:
            nxt = R.out[cells[-1]][0]
            cells.append(nxt)
        side_entr = [d for d, c in enumerate(cells) if len(R.inn[c]) >= 2]
        exits.append((len(cells), side_entr))
    return entries, exits


def census(R: Recolorability):
    out = []
    for (x, y) in spines(R):
        M = len(R.path(x, y)) - 1
        entries, exits = road_profile(R, x, y)
        deep_split_entries = sum(1 for d, ss in entries
                                 if d >= 3 and 0 in ss)
        deep_exits = sum(1 for d, _ in exits if d >= 3)
        exits2 = sum(1 for d, _ in exits if d >= 2)
        can_pair = len(entries) >= 2 and exits2 >= 2
        if M == 0:
            can_half = can_pair and deep_split_entries >= 1 and deep_exits >= 1
            can_H = can_pair and deep_split_entries >= 2 and deep_exits >= 2
        else:
            can_half = can_pair and deep_split_entries >= 1 and deep_exits >= 1
            can_H = can_pair and deep_split_entries >= 1 and deep_exits >= 2
        out.append((M, len(entries), len(exits), deep_split_entries,
                    deep_exits, can_pair, can_half, can_H))
    return out


def main():
    stats = Counter()
    hosts = []
    files = [(f"n11/others_{i}", f"data/n11_none/others/others_{i}.dot")
             for i in range(1, 10)]
    files += [(f"n12/others_{i}", f"data/n12_none/others/others_{i}.dot")
              for i in range(1, 239)]
    for name, path in files:
        R = load_dot(path)
        rows = census(R)
        stats["multitrees"] += 1
        if any(r[6] for r in rows):
            stats["hosts_half"] += 1
            hosts.append((name, "half", rows))
        if any(r[7] for r in rows):
            stats["hosts_H"] += 1
            hosts.append((name, "H", rows))
        if any(r[5] for r in rows):
            stats["hosts_pair"] += 1
    print(dict(stats))
    for name, kind, rows in hosts[:20]:
        print(f"  {name}: {kind}  rows={rows}")
    if stats["hosts_H"] == 0:
        print("\nNO satisfies-none exemplar (n<=12) can host an H with the "
              "known gadget profiles -> the sub-threshold poly conjecture "
              "coherently covers all of them.")
    if stats["hosts_half"] == 0:
        print("None can host even a single compressed half.")


if __name__ == "__main__":
    main()
