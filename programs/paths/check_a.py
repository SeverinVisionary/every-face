"""check_a.py FILES    Proves that the path in each file is the only shortest path between its ends, and counts its faces.
A shortest path between two points of a convex solid meets no corner inside, meets every face in one segment at most, and becomes a
straight segment when the faces are unfolded one after another into the plane.  The program unfolds all chains of different faces that a
straight segment from the start can run through, as long as it is not certainly longer than the given path.
Numbers in the plane are intervals of whole numbers over 2^200, always rounded outwards."""
import sys
from math import isqrt
from solid import read, spot, sub, dot
B = 200; ONE = 1 << B; R = isqrt(5 << 2 * B)
class I:
    __slots__ = ("l", "h")
    def __init__(s, l, h): s.l, s.h = l, h
    def __add__(s, o): return I(s.l + o.l, s.h + o.h)
    def __sub__(s, o): return I(s.l - o.h, s.h - o.l)
    def __mul__(s, o):
        p = (s.l * o.l, s.l * o.h, s.h * o.l, s.h * o.h); return I(min(p) >> B, -(-max(p) >> B))
    def __truediv__(s, o):
        assert o.l > 0; p = [(x << B, y) for x in (s.l, s.h) for y in (o.l, o.h)]
        return I(min(x // y for x, y in p), max(-(-x // y) for x, y in p))
    def root(s): return I(isqrt(max(s.l, 0) << B), isqrt(max(s.h, 0) << B) + 1)
def iv(x):                                                           # a + b sqrt 5
    f = lambda q: I((q.numerator << B) // q.denominator, -((-q.numerator << B) // q.denominator))
    return f(x.a) + f(x.b) * I(R, R + 1)
def det(a, b): return a[0] * b[1] - a[1] * b[0]
def flat(P, F):                                                      # corners of each face in plane coordinates, first corner at 0, first side to the right
    out = []
    for c in F:
        o = P[c[0]]; u = sub(P[c[1]], o); l = iv(dot(u, u)).root(); out.append((o, u, l, sub(P[c[2]], o)))
    return out
def place(frame, p):
    o, u, l, w = frame; d = sub(p, o); uu, uw, ww, ud, wd = dot(u, u), dot(u, w), dot(w, w), dot(u, d), dot(w, d)
    g = uu * ww - uw * uw                                            # area squared; height of w over u is root(g/uu)
    return (iv(ud) / l, iv(uu * wd - uw * ud) / (iv(g).root() * l))
def run(name, cap=None):
    P, F, side, ends, path = read(name); fr = flat(P, F); L = [[place(fr[f], P[v]) for v in c] for f, c in enumerate(F)]
    s = place(fr[path[0]], spot(P, F, ends["from"])); t = place(fr[path[-1]], spot(P, F, ends["to"]))
    start = [(x - s[0], y - s[1]) for x, y in L[path[0]]]            # the start is the point 0
    def next_face(f, X, i):                                          # X: corners of f in the plane.  Unfold the neighbour over side i
        c = F[f]; g, j = side[(c[(i + 1) % len(c)], c[i])]; a, b = X[i], X[(i + 1) % len(c)]; G = L[g]; q, p = G[j], G[(j + 1) % len(G)]     # p -> a, q -> b
        d = (p[0] - q[0], p[1] - q[1]); e = (a[0] - b[0], a[1] - b[1]); n = d[0] * d[0] + d[1] * d[1]
        co, si = (d[0] * e[0] + d[1] * e[1]) / n, (d[0] * e[1] - d[1] * e[0]) / n
        m = lambda z: (b[0] + co * (z[0] - q[0]) - si * (z[1] - q[1]), b[1] + si * (z[0] - q[0]) + co * (z[1] - q[1]))
        return g, j, m
    def length(z): return (z[0] * z[0] + z[1] * z[1]).root()
    f, X, sides = path[0], start, []                                 # the given path
    for g in path[1:]:
        i = [k for k in range(len(F[f])) if side[(F[f][(k + 1) % len(F[f])], F[f][k])][0] == g]; assert len(i) == 1, "faces of the path are not neighbours"
        sides.append((X[i[0]], X[(i[0] + 1) % len(X)])); f, _, m = next_face(f, X, i[0]); X = [m(z) for z in L[f]]
    e = m(t); assert all(det(a, e).l > 0 and det(e, b).l > 0 for a, b in sides), "the segment does not cross the sides of the path"
    best = length(e); cap = best.h if cap is None else cap; found = []; chains = 0
    def walk(f, X, came, lo, hi, seen):
        nonlocal chains; chains += 1
        for i in range(len(X)):
            if i == came: continue
            a, b = X[i], X[(i + 1) % len(X)]
            if lo is not None and (max(det(lo, a).h, det(lo, b).h) < 0 or max(det(a, hi).h, det(b, hi).h) < 0): continue     # no direction left
            d = (b[0] - a[0], b[1] - a[1]); dd = d[0] * d[0] + d[1] * d[1]; ad = a[0] * d[0] + a[1] * d[1]
            far = length(a).l if ad.l > 0 else length(b).l if (dd + ad).h < 0 else (det(a, b) / dd.root()).l     # distance of the side from 0, or less
            if far > cap: continue
            g, j, m = next_face(f, X, i)
            if g in seen: continue
            l2 = a if lo is None or det(lo, a).l > 0 else lo; h2 = b if hi is None or det(b, hi).l > 0 else hi
            if g == path[-1]:
                e = m(t)
                if det(l2, e).h >= 0 and det(e, h2).h >= 0 and length(e).l <= cap: found.append((seen + (g,), length(e)))
            walk(g, [m(z) for z in L[g]], j, l2, h2, seen + (g,))
    walk(path[0], start, None, None, None, (path[0],))
    return tuple(path), best, found, chains, len(F)
if __name__ == "__main__":
    for name in sys.argv[1:]:
        path, best, found, chains, faces = run(name)
        assert [c for c, _ in found] == [path], "another path is as short: " + str([[f + 1 for f in c] for c, _ in found])
        print(f"{name}: path through {len(path)} of {faces} faces, length {best.l / ONE:.6f}, the only shortest one ({chains} chains): OK")
