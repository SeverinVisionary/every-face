"""count_b.py    The same numbers as count_a.py in another way, with exact coordinates.
All mirrors of the solid are computed as planes; a walk from chamber to chamber may start anywhere and may cross every mirror once."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "paths"))
from solid import read, R5, sub, dot
from count_a import count
def add(a, b): return [x + y for x, y in zip(a, b)]
def key(p): return tuple((x.a, x.b) for x in p)
def walks(name):
    P, F, side, _, _ = read(os.path.join(HERE, "..", "paths", f"regular_{name}.txt")); P = [[R5(4) * x for x in p] for p in P]
    corners = {key(p) for p in P}; mirrors = []
    for i, p in enumerate(P):                                        # a mirror that moves a corner p to q is the plane halfway between them
        for q in P[:i]:
            n = sub(p, q); nn = dot(n, n)
            # image of x: x - 2 (x.n)/(n.n) n; multiplied by n.n to stay without division
            image = [[nn * a - R5(2) * dot(x, n) * b for a, b in zip(x, n)] for x in P]; scaled = {key([nn * a for a in x]) for x in P}
            if {key(x) for x in image} == scaled: mirrors.append(n)
    planes = []                                                      # one normal for each plane
    for n in mirrors:
        if not any(all((n[i] * m[j] - n[j] * m[i]).sign() == 0 for i in range(3) for j in range(i)) for m in planes): planes.append(n)
    chamber = {}                                                     # sides of an inner point of the chamber -> its face, edge, corner
    for f, c in enumerate(F):
        mid = [R5(0)] * 3
        for v in c: mid = add(mid, P[v])
        for i in range(len(c)):
            a, b = c[i - 1], c[i]; e = add(P[a], P[b])
            for v in (a, b):                                         # a point inside the triangle middle of the face, middle of the edge, corner
                k = R5(len(c)); x = add(add(mid, [k * t for t in e]), [k * t for t in P[v]]); s = tuple(dot(x, n).sign() for n in planes); assert 0 not in s and s not in chamber
                chamber[s] = (("f", f), ("e", frozenset((a, b))), ("v", v))
    best = {"f": 0, "fv": 0, "fe": 0}
    def go(s, used, seen):
        for k in best: best[k] = max(best[k], sum(x[0] in k for x in seen))
        for i in range(len(s)):
            if used >> i & 1: continue
            t = s[:i] + (-s[i],) + s[i + 1:]                         # a neighbour differs in the side of one mirror only
            if t in chamber: go(t, used | 1 << i, seen | set(chamber[t]))
    for s in chamber: go(s, 0, frozenset(chamber[s]))
    return len(planes), len(chamber), best
if __name__ == "__main__":
    for name in ("tetrahedron", "cube", "octahedron", "dodecahedron", "icosahedron"):
        m, c, best = walks(name); a = count(name); assert m == a[0] and best == a[3], (name, m, best, a)
        print(f"{name}: {m} mirrors, {c} chambers, walks from every chamber: same numbers as count_a.py")
    print("SECOND COUNT OK")
