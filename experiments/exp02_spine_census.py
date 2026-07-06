"""exp02: spine census of the satisfies-none polytrees and of R_np.

Spine = pair (x, y), x merge (indeg>=2), y split (outdeg>=2), x <=_R y.
By Lemma 29.1 free conflict edges exist exactly over spines; the corridor of a
spine is the unique path x -> y.  Census: spine count, corridor length
(M = dist(x,y)), internal cells (corridor minus endpoints), entries
(in-neighbours of x), exits (out-neighbours of y).

R_np is transcribed from docs/research_note.tex §np-comp (30 colours).
"""
from __future__ import annotations

from tools.ftmr import check_edges
from tools.orient import load_dot, merges, spines, splits
from tools.recolor import Recolorability

# colour ids for R_np (see comment mapping in exp02 header)
R_NP_ARCS = [
    (2, 7), (3, 8), (4, 9), (5, 10),          # c_vki_s -> c_vli_s
    (7, 12), (8, 13), (9, 14), (10, 15),      # c_vli_s -> c_Vi_s
    (12, 25), (13, 25), (14, 25), (15, 25),   # c_Vi_s -> c_l
    (25, 11),                                  # c_l -> c_vl_t
    (25, 28), (28, 27), (27, 26), (26, 29),    # c_l -> c2 -> c1 -> c0 -> c_r
    (20, 0), (0, 29),                          # c_vr_s -> c_vu_s -> c_r
    (29, 1), (1, 6),                           # c_r -> c_vu_t -> c_vk_t
    (29, 16), (29, 17), (29, 18), (29, 19),    # c_r -> c_Vi_t
    (16, 21), (17, 22), (18, 23), (19, 24),    # c_Vi_t -> c_vri_t
]
NAMES = {25: "c_l", 26: "c_0", 27: "c_1", 28: "c_2", 29: "c_r"}


def census(name: str, R: Recolorability, ftmr=True):
    sp = spines(R)
    print(f"{name}: k={R.k}  merges={merges(R)}  splits={splits(R)}")
    if ftmr:
        f = check_edges(R.k, R.arcs)
        print(f"   (CP,CV,NCE) = {(f.CP, f.CV, f.NCE)}")
    for (x, y) in sp:
        W = R.path(x, y)
        print(f"   spine ({x},{y}): corridor={W} M={len(W)-1} "
              f"internal={len(W)-2 if len(W) >= 2 else 0} "
              f"entries={sorted(R.inn[x])} exits={sorted(R.out[y])}")
    if not sp:
        print("   (no spines: class (M), inside NCE)")
    print()


def main():
    for i in range(1, 10):
        path = f"data/n11_none/others/others_{i}.dot"
        census(f"others_{i}", load_dot(path))

    R_np = Recolorability(30, R_NP_ARCS)
    # multitree sanity: polytree = orientation of a tree (29 arcs, 30 verts,
    # connected underlying graph)
    import networkx as nx
    und = nx.Graph()
    und.add_nodes_from(range(30))
    und.add_edges_from(R_NP_ARCS)
    assert nx.is_tree(und), "R_np underlying graph is not a tree!"
    census("R_np", R_np, ftmr=False)  # FTMR OOMs at k=30; conditions not needed


if __name__ == "__main__":
    main()
