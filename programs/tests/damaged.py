"""damaged.py CHECK_B WORKDIR    Plants errors in the example files; both checkers must refuse every damaged file."""
import glob, os, random, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "paths"); W = sys.argv[2]; os.makedirs(W, exist_ok=True); rnd = random.Random(1)
def refused(lines, what, n=[0]):
    n[0] += 1; name = os.path.join(W, f"{n[0]:03d}.txt"); open(name, "w").write("\n".join(lines) + "\n")
    a = subprocess.run([sys.executable, "-B", os.path.join(D, "check_a.py"), name], capture_output=True, text=True); b = subprocess.run([sys.argv[1], name], capture_output=True, text=True)
    assert a.returncode and "OK" not in a.stdout and b.returncode and "REFUSED" in b.stdout, (name, what, a.stdout, b.stdout); return n[0]
def row(L, word): return [i for i, l in enumerate(L) if l.startswith(word)]
total = 0
for f in sorted(glob.glob(os.path.join(D, "*.txt"))):
    L = [l.strip() for l in open(f) if not l.startswith("#")]; p = row(L, "path")[0]; path = L[p].split()[1:]; faces = {i + 1: set(L[k].split()[1:]) for i, k in enumerate(row(L, "face"))}
    def change(i, new): M = L[:]; M[i] = new; return M
    near = lambda a, b: len(faces[int(a)] & faces[int(b)]) == 2
    # another chain of faces with the same ends: the shortest chain of neighbours
    prev = {path[0]: None}; todo = [path[0]]
    for a in todo:
        for b in map(str, faces):
            if b not in prev and near(a, b): prev[b] = a; todo.append(b)
    q = [path[-1]]
    while prev[q[-1]]: q.append(prev[q[-1]])
    if q[::-1] != path: total = refused(change(p, "path " + " ".join(q[::-1])), "other faces")
    total = refused(change(p, "path " + " ".join(path[:1] + path[2:])), "a face left out of the path")
    total = refused(change(p, "path " + " ".join(path[:-1])), "path ends too early")
    k = rnd.choice(row(L, "face")); total = refused(L[:k] + L[k + 1:], "a face is missing")
    w = L[k].split(); total = refused(change(k, " ".join(w[:1] + w[:0:-1])), "a face turned over")
    k = row(L, "from")[0]; w = L[k].split(); total = refused(change(k, " ".join(w[:2] + ["0"] + w[3:])), "start on the edge of its face")
    k = row(L, "point")[0]; total = refused(change(k, L[k + 1]), "a corner moved onto another one")
    for word in ("from", "to", "path"):
        k = row(L, word)[0]; total = refused(L[:k] + L[k + 1:], "the line " + word + " is missing"); total = refused(L + [L[k]], "the line " + word + " is given twice")
    k = row(L, "point")[0]; w = L[k].split(); total = refused(change(k, " ".join(w[:1] + ["0.5"] + w[2:])), "a decimal number")
    if len(path) == len(faces):                                      # double pyramids: the way back in reverse order round the first tip is longer
        k = row(L, "from")[0]; w = L[k].split(); m = w[:]; c = L[row(L, "face")[int(w[1]) - 1]].split()[1:]; d = L[row(L, "face")[int(path[1]) - 1]].split()[1:]
        i = [j for j, v in enumerate(c) if v not in d][0]; m[2 + i] = str(40 * int(w[2 + i])); total = refused(change(k, " ".join(m)), "start too far on the short side")
T = [l.strip() for l in open(os.path.join(D, "regular_tetrahedron.txt")) if not l.startswith("#")]
total = refused(T + [T[i] for i in row(T, "face")], "every face twice"); total = refused(T + ["point 0 0 0"], "a corner in no face"); total = refused(T + ["face 1 2"], "a face with two corners"); total = refused(T + ["face 1 1 2"], "a corner twice in a face")
total = refused([], "an empty file")
print("DAMAGED FILES ALL REFUSED:", total)
