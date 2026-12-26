"""Reads a solid with one path from a text file and checks the solid exactly.
Numbers are a + b*sqrt(5) with fractions a, b, written as 3, -1/2, 1/2+1/2r or 1/2-1/2r.

point X Y Z      a corner
face  I J K ...  a face, its corners (counted from 1) counterclockwise seen from outside
from  F W W ...  the start: the point of face F with these positive weights on its corners; "to" is the same for the end
path  F G ...    the faces that the path visits, in order"""
import re
from fractions import Fraction as Q
class R5:                                                            # a + b sqrt 5, exact
    __slots__ = ("a", "b")
    def __init__(s, a, b=0): s.a, s.b = Q(a), Q(b)
    def __add__(s, o): return R5(s.a + o.a, s.b + o.b)
    def __sub__(s, o): return R5(s.a - o.a, s.b - o.b)
    def __mul__(s, o): return R5(s.a * o.a + 5 * s.b * o.b, s.a * o.b + s.b * o.a)
    def sign(s):
        a, b = (s.a > 0) - (s.a < 0), (s.b > 0) - (s.b < 0)
        if a * b >= 0: return a or b
        return a if s.a ** 2 > 5 * s.b ** 2 else b
def number(t):
    m = re.fullmatch(r"(?:([+-]?\d+(?:/\d+)?)(?![\d/r]))?(?:([+-]?\d+(?:/\d+)?)r)?", t); assert m and t, t
    return R5(Q(m[1] or 0), Q(m[2] or 0))
sub = lambda a, b: [x - y for x, y in zip(a, b)]
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross(a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
def read(name):
    P, F, ends, path = [], [], {}, []
    for line in open(name):
        w = line.split("#")[0].split()
        if not w: continue
        assert w[0] not in ends and not (w[0] == "path" and path), "line given twice"
        if w[0] == "point": P.append([number(t) for t in w[1:]]); assert len(w) == 4
        elif w[0] == "face": F.append([int(t) - 1 for t in w[1:]])
        elif w[0] in ("from", "to"): ends[w[0]] = (int(w[1]) - 1, [Q(int(t)) for t in w[2:]])
        elif w[0] == "path": path = [int(t) - 1 for t in w[1:]]
        else: raise ValueError(line)
    side = {}
    for f, c in enumerate(F):
        assert len(c) == len(set(c)) >= 3 and all(0 <= v < len(P) for v in c), "bad face"
        for i, v in enumerate(c): k = (v, c[(i + 1) % len(c)]); assert k not in side, "side used twice"; side[k] = (f, i)
    assert all((b, a) in side for a, b in side), "surface not closed"
    assert len(P) - len(side) // 2 + len(F) == 2 and {v for c in F for v in c} == set(range(len(P)))
    for c in F:                                                      # every other corner is below the plane of the face, so the solid is convex
        n = cross(sub(P[c[1]], P[c[0]]), sub(P[c[2]], P[c[1]]))
        assert all((dot(n, sub(p, P[c[0]])).sign() == 0) if v in c else (dot(n, sub(p, P[c[0]])).sign() < 0) for v, p in enumerate(P)), "not convex, or a face is not flat"
        for i in range(len(c)): assert dot(n, cross(sub(P[c[i]], P[c[i - 1]]), sub(P[c[(i + 1) % len(c)]], P[c[i]]))).sign() > 0, "face not convex"
    for f, w in ends.values(): assert len(w) == len(F[f]) and min(w) > 0, "end point not inside its face"
    assert set(ends) == {"from", "to"} and len(path) == len(set(path)) >= 2 and path[0] == ends["from"][0] and path[-1] == ends["to"][0], "bad path"
    return P, F, side, ends, path
def spot(P, F, end):
    f, w = end; s = sum(w); z = [R5(0)] * 3
    for v, x in zip(F[f], w): z = [a + b * R5(x / s) for a, b in zip(z, P[v])]
    return z
