"""count_a.py    How many faces can a shortest path visit at most?  (Table 1 of the paper and of the complete proof)
A chamber of a regular solid is a triple: a face, a side of it, an end of the side.  Two chambers are neighbours if they differ in one
of the three.  A walk that crosses no mirror twice is a shortest walk from chamber to chamber.  The program goes through all shortest
walks from one chamber and counts the faces, edges and corners that occur.  Only the lists of faces are used, no coordinates."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
def chambers(name):
    F = [[int(t) for t in l.split()[1:]] for l in open(os.path.join(HERE, "..", "paths", f"regular_{name}.txt")) if l.startswith("face")]
    C = [(f, frozenset((c[i - 1], c[i])), v) for f, c in enumerate(F) for i in range(len(c)) for v in (c[i - 1], c[i])]
    near = {c: [d for d in C if sum(x != y for x, y in zip(c, d)) == 1] for c in C}; assert all(len(n) == 3 for n in near.values())
    return C, near
def count(name):
    C, near = chambers(name); far = {C[0]: 0}; todo = [C[0]]
    for c in todo:
        for d in near[c]:
            if d not in far: far[d] = far[c] + 1; todo.append(d)
    best = {}; walks = 0
    def go(c, f, e, v):
        nonlocal walks
        for k, n in (("f", len(f)), ("fv", len(f) + len(v)), ("fe", len(f) + len(e))): best[k] = max(best.get(k, 0), n)
        up = [d for d in near[c] if far[d] > far[c]]; walks += not up
        for d in up: go(d, f | {d[0]}, e | {d[1]}, v | {d[2]})
    c = C[0]; go(c, {c[0]}, {c[1]}, {c[2]}); n = [len({c[i] for c in C}) for i in range(3)]
    return max(far.values()), walks, {"f": n[0], "fv": n[0] + n[2], "fe": n[0] + n[1]}, best
if __name__ == "__main__":
    for name in ("tetrahedron", "cube", "octahedron", "dodecahedron", "icosahedron"):
        m, w, all_, best = count(name)
        print(f"{name}: {m} mirrors, {w} longest walks;", "; ".join(f"{t} at most {best[k]} of {all_[k]}" for k, t in (("f", "the solid"), ("fv", "corners cut"), ("fe", "edges cut"))))
        assert all(best[k] < all_[k] for k in ("fv", "fe")) and (best["f"] < all_["f"] or name == "tetrahedron")
    print("COUNT OK")
