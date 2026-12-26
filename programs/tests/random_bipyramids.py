"""random_bipyramids.py CHECK_B WORKDIR NUMBER    Test of Proposition 5 on random bipyramids with whole-number corners.
Where the half-way rays of both tips enter faces next to the first face of the shortest path between the tips, the proposition gives
a path with a definite order of all 2n faces.  The program writes this path into a file, with ends close to the tips, and both checkers must accept it."""
import math, os, random, subprocess, sys
from fractions import Fraction as Q
CB, W, N = sys.argv[1], sys.argv[2], int(sys.argv[3]); os.makedirs(W, exist_ok=True); rnd = random.Random(11); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "paths")); A = os.path.join(sys.path[0], "check_a.py")
sub = lambda a, b: [x - y for x, y in zip(a, b)]; dot = lambda a, b: sum(x * y for x, y in zip(a, b)); size = lambda a: math.sqrt(dot(a, a))
def angle(o, a, b): u, v = sub(a, o), sub(b, o); return math.acos(max(-1, min(1, dot(u, v) / size(u) / size(v))))
def crossing(o1, o2, p, q):                                          # shortest way from o1 to o2 over the line pq: length and place (0 = p, 1 = q)
    d = sub(q, p); l = size(d); foot = [dot(sub(o, p), d) / l for o in (o1, o2)]; h = [math.sqrt(max(0, dot(sub(o, p), sub(o, p)) - t * t)) for o, t in zip((o1, o2), foot)]
    return math.hypot(foot[0] - foot[1], h[0] + h[1]), (foot[0] + (foot[1] - foot[0]) * h[0] / (h[0] + h[1])) / l
done = {}; goal = {3: N * 4 // 10, 4: N * 3 // 10, 5: N * 2 // 10, 6: N // 10}; tried = 0
while any(done.get(n, 0) < g for n, g in goal.items()):
    tried += 1; n = rnd.choice([m for m, g in goal.items() if done.get(m, 0) < g]); pts = [(rnd.randint(-20, 20), rnd.randint(-20, 20)) for _ in range(n)]; c = [sum(p[i] for p in pts) / n for i in (0, 1)]
    B = sorted(pts, key=lambda p: math.atan2(p[1] - c[1], p[0] - c[0])); t = lambda i: B[i % n]
    if any((t(i + 1)[0] - t(i)[0]) * (t(i + 2)[1] - t(i)[1]) - (t(i + 1)[1] - t(i)[1]) * (t(i + 2)[0] - t(i)[0]) <= 8 for i in range(n)): continue
    O = [(rnd.randint(-20, 20), rnd.randint(-20, 20), z) for z in (rnd.randint(1, 25), -rnd.randint(1, 25))]; V = [(*p, 0) for p in B] + O
    F = [(i, (i + 1) % n, n) for i in range(n)] + [((i + 1) % n, i, n + 1) for i in range(n)]
    def normal(f): a, b = sub(V[f[1]], V[f[0]]), sub(V[f[2]], V[f[0]]); return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    if any(dot(normal(f), sub(V[v], V[f[0]])) >= 0 for f in F for v in range(n + 2) if v not in f): continue        # the 2n triangles must be the faces
    ways = sorted((*crossing(O[0], O[1], V[i], V[(i + 1) % n]), i) for i in range(n) if 0 < crossing(O[0], O[1], V[i], V[(i + 1) % n])[1] < 1)
    if not ways or (len(ways) > 1 and ways[1][0] < 1.01 * ways[0][0]): continue
    _, s, i = ways[0]
    if not .02 < s < .98: continue
    z = [a + s * (b - a) for a, b in zip(V[i], V[(i + 1) % n])]; ends = []
    for k in (0, 1):
        o = O[k]; al = [angle(o, V[j], V[(j + 1) % n]) for j in range(n)]; half = sum(al) / 2; up = angle(o, z, V[(i + 1) % n]); down = al[i] - up
        a = sum(al[(i + j) % n] for j in range(1, n - 1)) + up       # from z through corner i+1 to the last corner but one
        b = sum(al[(i - j) % n] for j in range(1, n - 1)) + down     # the other way round
        j = (i - 1) % n if a < half - .05 and half - a < al[(i - 1) % n] else (i + 1) % n if b < half - .05 and half - b < al[(i + 1) % n] else None
        if j is None: break
        ends.append((k, j, (half - .02 - a) if j == (i - 1) % n else (half - .02 - b), al[j]))
    if len(ends) < 2: continue
    lines = ["point %d %d %d" % v for v in V] + ["face %d %d %d" % tuple(x + 1 for x in f) for f in F]; order = []; W3 = []
    for k, j, turn, whole in ends:                                   # a point near tip k in the face over side j
        left = j == (i - 1) % n                                      # reached with growing numbers and entered over corner j, or the other way and entered over corner j+1
        p, q = (V[j], V[(j + 1) % n]) if left else (V[(j + 1) % n], V[j]); u, v = sub(p, O[k]), sub(q, O[k]); lu, lv = size(u), size(v)
        W3.append((k, j, left, math.sin(whole - turn) / math.sin(whole) / lu, math.sin(turn) / math.sin(whole) / lv)); r = range(1, n) if left else range(-1, -n, -1); order.append([(i + d) % n + k * n for d in r][::-1] + [i + k * n])
    path = order[0] + order[1][::-1]; ok = False
    for far in (.1, .01, .001, .0001):
        rows = []
        for k, j, left, x, y in W3:
            g = far * min(size(sub(O[k], v)) for v in V[:n]); w = {j if left else (j + 1) % n: g * x, (j + 1) % n if left else j: g * y}; w = {a: max(1, round(1e7 * b)) for a, b in w.items()}; w[n + k] = 10 ** 7 - sum(w.values())
            rows.append(("from " if k == 0 else "to ") + " ".join(map(str, [j + k * n + 1] + [w[v] for v in F[j + k * n]])))
        name = os.path.join(W, "r%d.txt" % sum(done.values())); open(name, "w").write("\n".join(lines + rows + ["path " + " ".join(str(f + 1) for f in path)]) + "\n")
        if all(subprocess.run(c + [name], capture_output=True).returncode == 0 for c in ([sys.executable, "-B", A], [CB])): ok = True; break
    assert ok and len(path) == 2 * n, name
    done[n] = done.get(n, 0) + 1
print("RANDOM BIPYRAMIDS: every predicted path through all faces accepted by both checkers;", ", ".join(f"{done[n]} over {n}-gons" for n in sorted(done)))
