// check_b FILES    Second check of the files described in solid.py.  Shares no code with check_a.py.
// That the corners of a face lie exactly in one plane cannot be seen with enclosures; it is tested here up to 1e-9 and exactly in solid.py.
// Numbers are pairs of doubles that enclose the true value; every result is widened by one step in the last place.
// An unfolding is kept as a map of space: a base point, its place in the plane, and the two directions of space that became "right"
// and "up".  Turning over an edge changes only the part of these directions that is perpendicular to the edge.
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>
struct I { double l, h; I(double x = 0) : l(x), h(x) {} I(double a, double b) : l(a), h(b) {} };
static I wide(double a, double b) { return I(std::nextafter(a, -INFINITY), std::nextafter(b, INFINITY)); }
static I operator+(I a, I b) { return wide(a.l + b.l, a.h + b.h); }
static I operator-(I a, I b) { return wide(a.l - b.h, a.h - b.l); }
static I operator*(I a, I b) {
    double p[4] = {a.l * b.l, a.l * b.h, a.h * b.l, a.h * b.h};
    return wide(std::fmin(std::fmin(p[0], p[1]), std::fmin(p[2], p[3])), std::fmax(std::fmax(p[0], p[1]), std::fmax(p[2], p[3])));
}
static I inv(I a) { if (!(a.l > 0)) throw "division"; return wide(1 / a.h, 1 / a.l); }
static I root(I a) { if (a.h < 0) throw "root"; return wide(std::sqrt(std::fmax(a.l, 0)), std::sqrt(a.h)); }
struct V { I x, y, z; };
static V operator-(V a, V b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
static V operator+(V a, V b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
static V operator*(I s, V a) { return {s * a.x, s * a.y, s * a.z}; }
static I dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static V cross(V a, V b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
static V unit(V a) { return inv(root(dot(a, a))) * a; }
struct P2 { I x, y; };
static I det(P2 a, P2 b) { return a.x * b.y - a.y * b.x; }
static I len(P2 a) { return root(a.x * a.x + a.y * a.y); }
static long long whole(const std::string &t) { // digits only, small enough to be exact as a double
    if (t.empty() || t.size() > 15 || t.find_first_not_of("0123456789") != std::string::npos) throw "not a whole number";
    return atoll(t.c_str());
}
static bool rational(std::string t, I &r) { // 3, -1/2
    bool minus = t[0] == '-';
    if (minus || t[0] == '+') t.erase(0, 1);
    size_t k = t.find('/');
    double p = whole(t.substr(0, k)), q = k == std::string::npos ? 1 : whole(t.substr(k + 1));
    if (q <= 0) return false;
    r = I(p) * inv(q);
    if (minus) r = I(0) - r;
    return true;
}
static I number(std::string t) { // a, b r, or a followed by b r
    I a, b;
    if (t.back() != 'r') { if (!rational(t, a)) throw "number"; return a; }
    t.pop_back();
    size_t k = t.find_last_of("+-");
    std::string first = k == std::string::npos || k == 0 ? "0" : t.substr(0, k), second = k == std::string::npos ? t : t.substr(t[k] == '+' ? k + 1 : k);
    if (!rational(first, a) || !rational(second, b)) throw "number";
    return a + b * root(I(5));
}
struct Map { V o; P2 at; V right, up; P2 operator()(V p) const { V d = p - o; return {at.x + dot(d, right), at.y + dot(d, up)}; } };
static std::vector<V> P; static std::vector<std::vector<int>> F; static std::vector<int> path;
static V s, t; static double cap; static int hits, chains; static bool given;
static V normal(int f) { return unit(cross(P[F[f][1]] - P[F[f][0]], P[F[f][2]] - P[F[f][0]])); }
static int across(int a, int b) { // the face with the side b -> a
    for (size_t g = 0; g < F.size(); g++) for (size_t i = 0; i < F[g].size(); i++) if (F[g][i] == b && F[g][(i + 1) % F[g].size()] == a) return g;
    throw "open surface";
}
static Map turn(const Map &m, int f, int g, int a, int b) { // from face f over the side a -> b into face g
    V d = unit(P[b] - P[a]), out = cross(d, normal(f)), in = cross(d, normal(g)); // both point away from f, one in the plane of f, one in that of g
    auto w = [&](V u) { return dot(u, d) * d + dot(u, out) * in; };
    return {P[a], m(P[a]), w(m.right), w(m.up)};
}
struct Side { P2 a, b; };
static void walk(const Map &m, std::vector<int> &seq, std::vector<Side> &sides, P2 lo, P2 hi) {
    chains++;
    int f = seq.back(), n = F[f].size();
    if (f == path.back()) {
        P2 e = m(t);
        bool possible = true, certain = true;
        for (auto &x : sides) { I u = det(x.a, e), v = det(e, x.b); possible &= u.h >= 0 && v.h >= 0; certain &= u.l > 0 && v.l > 0; }
        if (possible && len(e).l <= cap) hits++, given |= certain && seq == path;
    }
    for (int i = 0; i < n; i++) {
        int a = F[f][i], b = F[f][(i + 1) % n];
        if (seq.size() > 1) { int c = seq[seq.size() - 2]; if (across(a, b) == c) continue; }
        P2 A = m(P[a]), B = m(P[b]), D = {B.x - A.x, B.y - A.y};
        // The rays from 0 through all sides so far fill the angle from lo to hi.  This face lies beyond the last side, so its corners are
        // seen within half a turn from lo and from hi, and the signs below say on which side of lo and hi they are.
        if (!sides.empty() && ((det(lo, A).h < 0 && det(lo, B).h < 0) || (det(A, hi).h < 0 && det(B, hi).h < 0))) continue;
        P2 lo2 = sides.empty() || det(lo, A).l > 0 ? A : lo, hi2 = sides.empty() || det(B, hi).l > 0 ? B : hi;
        I dd = D.x * D.x + D.y * D.y, before = I(0) - (A.x * D.x + A.y * D.y); // the nearest point of the line is A + (before/dd) D
        double far = before.h < 0 ? len(A).l : before.l > dd.h ? len(B).l : (det(A, B) * inv(root(dd))).l;
        if (far > cap) continue;
        int g = across(a, b);
        bool again = false;
        for (int x : seq) again |= x == g;
        if (again) continue;
        seq.push_back(g), sides.push_back({A, B});
        walk(turn(m, f, g, a, b), seq, sides, lo2, hi2);
        seq.pop_back(), sides.pop_back();
    }
}
static V inside(const std::vector<std::string> &w, int &f) {
    if (w.size() < 2) throw "end point is missing";
    f = whole(w[1]) - 1;
    if (f < 0 || f >= (int)F.size() || w.size() != F[f].size() + 2) throw "end point";
    V p; I sum = 0;
    for (size_t i = 0; i < F[f].size(); i++) { double x = whole(w[i + 2]); if (x <= 0) throw "weight"; sum = sum + I(x); p = p + I(x) * P[F[f][i]]; }
    return inv(sum) * p;
}
int main(int argc, char **argv) {
    int bad = 0;
    for (int k = 1; k < argc; k++) try {
        P.clear(), F.clear(), path.clear();
        std::vector<std::string> from, to;
        std::ifstream in(argv[k]);
        if (!in) throw "no such file";
        for (std::string l; std::getline(in, l);) {
            std::istringstream z(l.substr(0, l.find('#')));
            std::vector<std::string> w;
            for (std::string x; z >> x;) w.push_back(x);
            if (w.empty()) continue;
            if ((w[0] == "path" && !path.empty()) || (w[0] == "from" && !from.empty()) || (w[0] == "to" && !to.empty())) throw "line given twice";
            if (w[0] == "point" && w.size() == 4) P.push_back({number(w[1]), number(w[2]), number(w[3])});
            else if (w[0] == "face") { F.emplace_back(); for (size_t i = 1; i < w.size(); i++) F.back().push_back(whole(w[i]) - 1); }
            else if (w[0] == "path") for (size_t i = 1; i < w.size(); i++) path.push_back(whole(w[i]) - 1);
            else if (w[0] == "from") from = w;
            else if (w[0] == "to") to = w;
            else throw "unknown line";
        }
        // The surface: faces with three or more different corners, every side used once in each direction, every corner used, Euler's number 2.
        std::vector<std::vector<char>> used(P.size(), std::vector<char>(P.size(), 0));
        std::vector<char> touched(P.size(), 0);
        long long sides = 0;
        for (auto &c : F) {
            if (c.size() < 3) throw "face with fewer than three corners";
            for (int v : c) if (v < 0 || v >= (int)P.size()) throw "corner";
            for (size_t i = 0; i < c.size(); i++) {
                int u = c[i], v = c[(i + 1) % c.size()];
                for (size_t j = 0; j < i; j++) if (c[j] == u) throw "corner twice in a face";
                if (used[u][v]) throw "side used twice";
                used[u][v] = 1, touched[u] = 1, sides++;
            }
        }
        for (size_t u = 0; u < P.size(); u++) {
            if (!touched[u]) throw "corner in no face";
            for (size_t v = 0; v < P.size(); v++) if (used[u][v] && !used[v][u]) throw "open surface";
        }
        if (2 * (long long)P.size() - sides + 2 * (long long)F.size() != 4) throw "not a sphere";
        // The solid: corners of a face in one plane (up to rounding), all others certainly below it, all sides shared.
        for (size_t f = 0; f < F.size(); f++) {
            for (int v : F[f]) if (v < 0 || v >= (int)P.size()) throw "corner";
            V n = normal(f);
            for (size_t v = 0; v < P.size(); v++) {
                bool on = false;
                for (int x : F[f]) on |= x == (int)v;
                I h = dot(n, P[v] - P[F[f][0]]);
                if (on ? !(h.l <= 0 && h.h >= 0 && h.h - h.l < 1e-9) : !(h.h < 0)) throw "not a convex solid with these faces";
            }
            int m = F[f].size();
            for (int i = 0; i < m; i++) {
                across(F[f][i], F[f][(i + 1) % m]);
                if (!(dot(n, cross(P[F[f][(i + 1) % m]] - P[F[f][i]], P[F[f][(i + 2) % m]] - P[F[f][(i + 1) % m]])).l > 0)) throw "order of the corners";
            }
        }
        int a, b; s = inside(from, a), t = inside(to, b);
        if (path.size() < 2 || path[0] != a || path.back() != b) throw "path does not fit its ends";
        V r = unit(P[F[a][1]] - P[F[a][0]]);
        Map m{s, {0, 0}, r, cross(normal(a), r)}, x = m;
        for (size_t i = 0; i + 1 < path.size(); i++) { // length of the given path
            int f = path[i], found = -1;
            for (size_t j = 0; j < F[f].size(); j++) if (across(F[f][j], F[f][(j + 1) % F[f].size()]) == path[i + 1]) found = j;
            if (found < 0) throw "faces of the path are not neighbours";
            x = turn(x, f, path[i + 1], F[f][found], F[f][(found + 1) % F[f].size()]);
        }
        I L = len(x(t)); cap = L.h, hits = chains = 0, given = false;
        std::vector<int> seq{a}; std::vector<Side> none;
        walk(m, seq, none, {}, {});
        if (!given) throw "the segment does not run through the given faces";
        if (hits != 1) throw "another path is as short";
        printf("%s: path through %zu of %zu faces, length %.6f, the only shortest one (%d chains): OK\n", argv[k], path.size(), F.size(), L.l, chains);
    } catch (const char *e) { printf("%s: REFUSED, %s\n", argv[k], e); bad = 1; }
    return bad;
}
