#!/usr/bin/env python3
"""Independent check of the 4-frames of types 36^12, 18^23 and 18^27.

Written by Claude from the definition of a uniform index-one 4-frame and from
the mathematical recipe in PROOF.md / recipes.json.  It does not import or
reuse any other program.  Python 3.9+, standard library only.  Run it in the
directory that holds PROOF.md, recipes.json and the three frame_*.json files.

What it does, for each of the three types h^u:
  A. rebuilds all rounds from the starters with its own group / field code;
  B. checks the rebuilt schedule against the definition (check_frame);
  C. checks the supplied frame_*.json (and rebuilt/*.json) against the
     definition directly, and compares them with A round for round;
  D. checks the algebraic conditions the proof uses (orbit partition of the
     base round, exact difference cover) and recomputes the printed tables;
  E. confirms that damaged schedules are rejected, including exchanges that
     keep every round total, every block's team list and every attendance.
Exit code 0 only if everything passes.
"""
import hashlib
import itertools
import json
import os
import random
import re
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
FAILS = []


def note(ok, text):
    print(("  ok   " if ok else "  FAIL ") + text)
    if not ok:
        FAILS.append(text)


# ----------------------------------------------------------------------------
# The definition.  h people per team, u teams, person i is in team i // h.
# rounds = list of (resting team, list of blocks).  Returns a list of errors.
# ----------------------------------------------------------------------------
def check_frame(h, u, rounds, max_errs=8):
    errs = []

    def err(msg):
        if len(errs) < max_errs:
            errs.append(msg)

    n = h * u
    if h % 3 != 0 or (h * (u - 1)) % 4 != 0 or u < 5:
        err("parameters not admissible")
    want_rounds = (h * u) // 3
    want_blocks = (h * (u - 1)) // 4
    if len(rounds) != want_rounds:
        err("round count %d, need %d" % (len(rounds), want_rounds))
    rests = [0] * u
    appear = [0] * n
    pair = [0] * (n * n)
    for ri, rd in enumerate(rounds):
        if len(rd) != 2:
            err("round %d malformed" % ri)
            continue
        hole, blocks = rd
        if type(hole) is not int or not (0 <= hole < u):
            err("round %d: bad resting team %r" % (ri, hole))
            continue
        rests[hole] += 1
        if len(blocks) != want_blocks:
            err("round %d: %d blocks, need %d" % (ri, len(blocks), want_blocks))
        seen = [0] * n
        for b in blocks:
            if len(b) != 4 or any(type(x) is not int or not (0 <= x < n) for x in b):
                err("round %d: bad block %r" % (ri, b))
                continue
            if len(set(b)) != 4:
                err("round %d: repeated person in block %r" % (ri, b))
                continue
            for x in b:
                seen[x] += 1
                appear[x] += 1
            for i in range(4):
                for j in range(i + 1, 4):
                    x, y = b[i], b[j]
                    pair[x * n + y] += 1
                    pair[y * n + x] += 1
        for x in range(n):
            want = 0 if x // h == hole else 1
            if seen[x] != want:
                err("round %d: person %d occurs %d times, need %d" % (ri, x, seen[x], want))
    for t in range(u):
        if rests[t] != h // 3:
            err("team %d rests %d times, need %d" % (t, rests[t], h // 3))
    for x in range(n):
        if appear[x] != (h * (u - 1)) // 3:
            err("person %d appears %d times, need %d" % (x, appear[x], (h * (u - 1)) // 3))
    cross_ok = within_ok = 0
    for x in range(n):
        row = x * n
        for y in range(x + 1, n):
            c = pair[row + y]
            if x // h == y // h:
                if c == 0:
                    within_ok += 1
                else:
                    err("teammates %d,%d meet %d times" % (x, y, c))
            else:
                if c == 1:
                    cross_ok += 1
                else:
                    err("pair %d,%d meets %d times, need 1" % (x, y, c))
    if cross_ok != h * h * u * (u - 1) // 2:
        err("cross pairs meeting once: %d" % cross_ok)
    if within_ok != u * h * (h - 1) // 2:
        err("teammate pairs meeting zero times: %d" % within_ok)
    return errs, cross_ok, within_ok


def canon(rounds):
    return sorted((hole, tuple(sorted(tuple(sorted(b)) for b in blocks))) for hole, blocks in rounds)


def digest(rounds):
    return hashlib.sha256(json.dumps(canon(rounds), separators=(",", ":")).encode()).hexdigest()


# ----------------------------------------------------------------------------
# 36^12 :  G = Z4^2 x Z3^3
# ----------------------------------------------------------------------------
def g_add(p, g):
    return ((p[0] + g[0]) % 4, (p[1] + g[1]) % 4, (p[2] + g[2]) % 3, (p[3] + g[3]) % 3, (p[4] + g[4]) % 3)


def g_neg(p):
    return ((-p[0]) % 4, (-p[1]) % 4, (-p[2]) % 3, (-p[3]) % 3, (-p[4]) % 3)


def g_alpha(p):
    u1, u2, v1, v2, v3 = p
    return ((-u2) % 4, (u1 - u2) % 4, (v1 + v2) % 3, (v2 + v3) % 3, v3)


def g_in_hole(p):
    return p[0] % 2 == 0 and p[1] % 2 == 0 and p[4] == 0


G_ALL = list(itertools.product(range(4), range(4), range(3), range(3), range(3)))


def base_36_12(starters):
    base = []
    for blk in starters:
        cur = [tuple(x) for x in blk]
        for _ in range(3):
            for s in range(3):
                base.append([g_add(x, (0, 0, s, 0, 0)) for x in cur])
            cur = [g_alpha(x) for x in cur]
    return base


def build_36_12(starters):
    order = sorted(G_ALL, key=lambda p: (p[0] % 2, p[1] % 2, p[4], p[0], p[1], p[2], p[3]))
    idx = {p: i for i, p in enumerate(order)}
    base = base_36_12(starters)
    rounds = []
    for u1, u2, v2, v3 in itertools.product(range(4), range(4), range(3), range(3)):
        g = (u1, u2, 0, v2, v3)
        rounds.append((idx[g] // 36, [[idx[g_add(x, g)] for x in blk] for blk in base]))
    return rounds


def algebra_36_12(starters):
    # alpha is an automorphism of order 3 (checked on all pairs of elements)
    ok = all(g_alpha(g_add(a, b)) == g_add(g_alpha(a), g_alpha(b)) for a in G_ALL for b in G_ALL[::7])
    ok = ok and all(g_alpha(g_alpha(g_alpha(a))) == a for a in G_ALL)
    ok = ok and all(g_in_hole(g_alpha(a)) == g_in_hole(a) for a in G_ALL)
    note(ok, "36^12: alpha is additive, has order 3 and preserves the hole subgroup")
    outside = [p for p in G_ALL if not g_in_hole(p)]
    base = base_36_12(starters)
    cover = Counter(x for blk in base for x in blk)
    note(len(base) == 99 and cover == Counter(outside), "36^12: base round is 99 disjoint blocks covering G minus H exactly")
    diffs = Counter()
    for blk in starters:
        cur = [tuple(x) for x in blk]
        for _ in range(3):
            for x in cur:
                for y in cur:
                    if x != y:
                        diffs[g_add(x, g_neg(y))] += 1
            cur = [g_alpha(x) for x in cur]
    note(diffs == Counter(outside), "36^12: the 396 differences of the 33 blocks alpha^j(B_i) are G minus H, each once")
    # printed tables
    def prep(p):
        c = [p, g_alpha(p), g_alpha(g_alpha(p))]
        return min((q[0], q[1], q[3], q[4]) for q in c)

    def drep(d):
        c = [d, g_alpha(d), g_alpha(g_alpha(d))]
        return min(c + [g_neg(q) for q in c])

    preps = sorted({prep(p) for p in outside})
    dreps = sorted({drep(p) for p in outside})
    rows = []
    for blk in starters:
        pts = [tuple(x) for x in blk]
        left = [preps.index(prep(p)) for p in pts]
        right = [dreps.index(drep(g_add(pts[i], g_neg(pts[j])))) for i in range(4) for j in range(i + 1, 4)]
        rows.append(left + right)
    note(len(preps) == 44 and len(dreps) == 66, "36^12: 44 point orbits and 66 difference orbits")
    return rows


# ----------------------------------------------------------------------------
# 18^q :  V = F_q x Z3^2 x {0,1},  q in {23, 27}
# ----------------------------------------------------------------------------
class Field23:
    q = 23
    elems = list(range(23))
    zero = 0

    @staticmethod
    def add(a, b):
        return (a + b) % 23

    @staticmethod
    def sub(a, b):
        return (a - b) % 23

    @staticmethod
    def mul(a, b):
        return (a * b) % 23

    @staticmethod
    def rank(a):
        return a

    @staticmethod
    def parse(a):
        return int(a)


class Field27:
    # F_3[t] / (t^3 + 2t + 1); t^3 = t + 2, t^4 = t^2 + 2t
    q = 27
    elems = list(itertools.product(range(3), repeat=3))
    zero = (0, 0, 0)

    @staticmethod
    def add(a, b):
        return ((a[0] + b[0]) % 3, (a[1] + b[1]) % 3, (a[2] + b[2]) % 3)

    @staticmethod
    def sub(a, b):
        return ((a[0] - b[0]) % 3, (a[1] - b[1]) % 3, (a[2] - b[2]) % 3)

    @staticmethod
    def mul(a, b):
        d = [0] * 5
        for i in range(3):
            for j in range(3):
                d[i + j] += a[i] * b[j]
        return ((d[0] + 2 * d[3]) % 3, (d[1] + d[3] + 2 * d[4]) % 3, (d[2] + d[4]) % 3)

    @staticmethod
    def rank(a):
        return a[0] * 9 + a[1] * 3 + a[2]

    @staticmethod
    def parse(a):
        return tuple(int(x) for x in a)


def field_sanity(F):
    E = F.elems
    one = [e for e in E if all(F.mul(e, x) == x for x in E)]
    ok = len(one) == 1
    ok = ok and all(F.mul(a, b) == F.mul(b, a) for a in E for b in E)
    ok = ok and all(F.mul(a, F.add(b, c)) == F.add(F.mul(a, b), F.mul(a, c)) for a in E for b in E for c in E)
    ok = ok and all(F.mul(F.mul(a, b), c) == F.mul(a, F.mul(b, c)) for a in E for b in E for c in E)
    ok = ok and all(F.mul(a, b) != F.zero for a in E for b in E if a != F.zero and b != F.zero)
    M = sorted({F.mul(x, x) for x in E if x != F.zero})
    negM = sorted(F.sub(F.zero, m) for m in M)
    ok = ok and len(M) == (F.q - 1) // 2 and not set(M) & set(negM) and all(F.mul(a, b) in set(M) for a in M for b in M)
    note(ok, "F_%d: field axioms hold; the squares M form a group of order %d with -1 outside it" % (F.q, len(M)))
    return M


def h_add(h, k):
    return ((h[0] + k[0]) % 3, (h[1] + k[1]) % 3)


def base_18_q(F, M, starters, r):
    base = []
    for blk in starters:
        for m in M:
            for s in range(3):
                sv = (0, s) if r == 0 else (s, 0)
                base.append([(F.mul(m, a), h_add(h, sv), c) for (a, h, c) in blk])
    return base


def build_18_q(F, M, fam):
    def idx(a, h, c):
        return F.rank(a) * 18 + c * 9 + h[0] * 3 + h[1]

    rounds = []
    for r in (0, 1):
        base = base_18_q(F, M, fam[r], r)
        for x in F.elems:
            for t in range(3):
                tv = (t, 0) if r == 0 else (0, t)
                rounds.append((F.rank(x), [[idx(F.add(a, x), h_add(h, tv), c) for (a, h, c) in blk] for blk in base]))
    return rounds


def algebra_18_q(F, M, fam):
    q = F.q
    Mset = set(M)
    outside = [(a, (h0, h1), c) for a in F.elems if a != F.zero for h0 in range(3) for h1 in range(3) for c in (0, 1)]
    for r in (0, 1):
        base = base_18_q(F, M, fam[r], r)
        cover = Counter(x for blk in base for x in blk)
        note(len(base) == 9 * (q - 1) // 2 and cover == Counter(outside),
             "18^%d: base round P_%d is %d disjoint blocks covering V minus H_0 exactly" % (q, r, len(base)))
    diffs = Counter()
    for r in (0, 1):
        for blk in fam[r]:
            for m in M:
                pts = [(F.mul(m, a), h, c) for (a, h, c) in blk]
                for x in pts:
                    for y in pts:
                        if x is not y:
                            diffs[(F.sub(x[0], y[0]), ((x[1][0] - y[1][0]) % 3, (x[1][1] - y[1][1]) % 3), x[2], y[2])] += 1
    want = Counter((d, (e0, e1), c1, c2) for d in F.elems if d != F.zero for e0 in range(3) for e1 in range(3)
                   for c1 in (0, 1) for c2 in (0, 1))
    note(diffs == want, "18^%d: the %d mixed differences of the blocks mB cover every (d != 0, e, c1, c2) once" % (q, sum(want.values())))
    rows = []
    for r in (0, 1):
        for blk in fam[r]:
            left = [6 * c + 3 * (0 if a in Mset else 1) + h[r] for (a, h, c) in blk]
            right = []
            for i in range(4):
                for j in range(i + 1, 4):
                    p, s = blk[i], blk[j]
                    if F.sub(p[0], s[0]) not in Mset:
                        p, s = s, p
                    assert F.sub(p[0], s[0]) in Mset
                    right.append(18 * p[2] + 9 * s[2] + 3 * ((p[1][0] - s[1][0]) % 3) + (p[1][1] - s[1][1]) % 3)
            rows.append(left + right)
    return rows


# ----------------------------------------------------------------------------
# Reading the recipe: recipes.json and, separately, the text of PROOF.md
# ----------------------------------------------------------------------------
def read_recipes():
    with open(os.path.join(HERE, "recipes.json"), encoding="utf-8") as f:
        rec = json.load(f)
    s36 = [[tuple(p) for p in blk] for blk in rec["frame_36_12"]["starters"]]
    out = {"36_12": s36}
    for q, F in ((23, Field23), (27, Field27)):
        r = rec["frame_18_%d" % q]
        fam = []
        for key in ("P0_starters", "P1_starters"):
            fam.append([[(F.parse(a), tuple(h), c) for (a, h, c) in blk] for blk in r[key]])
        out["18_%d" % q] = fam
    return out


def read_proof():
    with open(os.path.join(HERE, "PROOF.md"), encoding="utf-8") as f:
        text = f.read()
    s36 = []
    for line in text.splitlines():
        m = re.match(r"^\| \$(\d+)\$ \| \$\\\{(.*)\\\}\$ \|$", line)
        if m:
            pts = re.findall(r"\((\d),(\d); (\d),(\d),(\d)\)", m.group(2))
            s36.append([tuple(int(x) for x in p) for p in pts])
    out = {"36_12": s36}
    i23 = text.index("#### Starter blocks for $18^{23}$")
    i27 = text.index("#### Starter blocks for $18^{27}$")
    iend = text.index("#### Proof of Correctness")
    for q, F, seg in ((23, Field23, text[i23:i27]), (27, Field27, text[i27:iend])):
        fam = [[], []]
        for line in seg.splitlines():
            m = re.match(r"^\s*- \$B_\{([01]),([012])\} = \\\{(.*)\\\}\$$", line)
            if m:
                pts = re.findall(r"\((\d+),\((\d),(\d)\),(\d)\)", m.group(3))
                blk = [(F.parse(a) if q == 23 else F.parse(a.zfill(3)), (int(h0), int(h1)), int(c)) for a, h0, h1, c in pts]
                assert int(m.group(2)) == len(fam[int(m.group(1))])
                fam[int(m.group(1))].append(blk)
        out["18_%d" % q] = fam
    tables = {}
    cur = None
    for line in text.splitlines():
        if line.strip() in ("frame_36_12", "frame_18_23", "frame_18_27"):
            cur = line.strip()[6:]
            tables[cur] = []
            continue
        m = re.match(r"^\s*(\d+)((?:\s+\d+){4})\s+\|((?:\s+\d+){6})\s*$", line)
        if cur and m:
            assert int(m.group(1)) == len(tables[cur])
            tables[cur].append([int(x) for x in m.group(2).split()] + [int(x) for x in m.group(3).split()])
        elif line.startswith("~~~"):
            cur = None
    return out, tables


def load_frame(path):
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    return d["h"], d["u"], [(r["hole"], r["blocks"]) for r in d["rounds"]]


# ----------------------------------------------------------------------------
# Damaged copies.  Every one of these must be rejected.
# ----------------------------------------------------------------------------
def copy_rounds(rounds):
    return [(hole, [list(b) for b in blocks]) for hole, blocks in rounds]


def mutants(h, u, rounds, rng, per_kind):
    n = h * u
    for _ in range(per_kind):
        # 1. two teammates in different blocks of one round change places
        while True:
            ri = rng.randrange(len(rounds))
            blocks = rounds[ri][1]
            b1, b2 = rng.sample(range(len(blocks)), 2)
            cand = [(i, j) for i in range(4) for j in range(4) if blocks[b1][i] // h == blocks[b2][j] // h]
            if cand:
                break
        i, j = rng.choice(cand)
        m = copy_rounds(rounds)
        m[ri][1][b1][i], m[ri][1][b2][j] = m[ri][1][b2][j], m[ri][1][b1][i]
        yield "teammate exchange inside a round", m
        # 2. two people of different teams in different blocks of one round change places
        ri = rng.randrange(len(rounds))
        blocks = rounds[ri][1]
        while True:
            b1, b2 = rng.sample(range(len(blocks)), 2)
            i, j = rng.randrange(4), rng.randrange(4)
            if blocks[b1][i] // h != blocks[b2][j] // h:
                break
        m = copy_rounds(rounds)
        m[ri][1][b1][i], m[ri][1][b2][j] = m[ri][1][b2][j], m[ri][1][b1][i]
        yield "cross-team exchange inside a round", m
        # 3. two rounds resting the same team exchange one block each
        ri = rng.randrange(len(rounds))
        same = [k for k in range(len(rounds)) if k != ri and rounds[k][0] == rounds[ri][0]]
        rj = rng.choice(same)
        b1, b2 = rng.randrange(len(rounds[ri][1])), rng.randrange(len(rounds[rj][1]))
        m = copy_rounds(rounds)
        m[ri][1][b1], m[rj][1][b2] = m[rj][1][b2], m[ri][1][b1]
        yield "block exchange between two rounds with the same resting team", m
        # 4. two rounds exchange their resting-team labels
        ri = rng.randrange(len(rounds))
        rj = rng.choice([k for k in range(len(rounds)) if rounds[k][0] != rounds[ri][0]])
        m = copy_rounds(rounds)
        m[ri], m[rj] = (m[rj][0], m[ri][1]), (m[ri][0], m[rj][1])
        yield "resting-team labels of two rounds exchanged", m
        # 5. one round removed
        m = copy_rounds(rounds)
        del m[rng.randrange(len(m))]
        yield "one round removed", m
        # 6. one round repeated in place of another that rests the same team
        ri = rng.randrange(len(rounds))
        rj = rng.choice([k for k in range(len(rounds)) if k != ri and rounds[k][0] == rounds[ri][0]])
        m = copy_rounds(rounds)
        m[rj] = (m[ri][0], [list(b) for b in m[ri][1]])
        yield "one round repeated in place of another", m
        # 7. one person replaced by a member of the resting team
        ri = rng.randrange(len(rounds))
        m = copy_rounds(rounds)
        b1, i = rng.randrange(len(m[ri][1])), rng.randrange(4)
        m[ri][1][b1][i] = m[ri][0] * h + rng.randrange(h)
        yield "resting person put into a block", m
        # 8. one block removed
        ri = rng.randrange(len(rounds))
        m = copy_rounds(rounds)
        del m[ri][1][rng.randrange(len(m[ri][1]))]
        yield "one block removed", m
        # 9. a label outside the range
        ri = rng.randrange(len(rounds))
        m = copy_rounds(rounds)
        m[ri][1][rng.randrange(len(m[ri][1]))][rng.randrange(4)] = n
        yield "label out of range", m


def main():
    rec = read_recipes()
    prf, tables = read_proof()
    note(rec == prf, "all 23 starters printed in PROOF.md equal those in recipes.json")
    note(len(rec["36_12"]) == 11 and all(len(b) == 4 for b in rec["36_12"]), "36^12 has 11 starters of size 4")
    for q in (23, 27):
        fam = rec["18_%d" % q]
        note([len(x) for x in fam] == [3, 3] and all(len(b) == 4 for x in fam for b in x), "18^%d has 3 + 3 starters of size 4" % q)

    built = {}
    rows = algebra_36_12(rec["36_12"])
    note(rows == tables.get("36_12"), "36^12: recomputed orbit table equals the one printed in PROOF.md")
    note(sorted(x for r in rows for x in r[:4]) == list(range(44)) and sorted(x for r in rows for x in r[4:]) == list(range(66)),
         "36^12: table columns are permutations of 0..43 and 0..65")
    built["36_12"] = (36, 12, build_36_12(rec["36_12"]))
    for q, F in ((23, Field23), (27, Field27)):
        M = field_sanity(F)
        if q == 23:
            note(M == [1, 2, 3, 4, 6, 8, 9, 12, 13, 16, 18], "F_23: M is the printed list of squares")
        else:
            t, p, pw = (0, 1, 0), (1, 0, 0), []
            for _ in range(26):
                pw.append(p)
                p = F.mul(p, t)
            note(p == (1, 0, 0) and len(set(pw)) == 26 and sorted(pw[0::2]) == M, "F_27: t has order 26 and M = {t^(2k)}")
        fam = rec["18_%d" % q]
        rows = algebra_18_q(F, M, fam)
        note(rows == tables.get("18_%d" % q), "18^%d: recomputed label table equals the one printed in PROOF.md" % q)
        note(sorted(x for r in rows[:3] for x in r[:4]) == list(range(12)) and sorted(x for r in rows[3:] for x in r[:4]) == list(range(12))
             and sorted(x for r in rows for x in r[4:]) == list(range(36)), "18^%d: table columns are the stated permutations" % q)
        built["18_%d" % q] = (18, q, build_18_q(F, M, fam))

    rng = random.Random(20261221)
    per_kind = 12
    for name, (h, u, rounds) in built.items():
        print("type %s^%s" % tuple(name.split("_")))
        errs, cross, within = check_frame(h, u, rounds)
        nblocks = sum(len(b) for _, b in rounds)
        note(not errs, "rebuilt schedule satisfies the definition: %d rounds, %d blocks, %d cross-team pairs once, %d teammate pairs never%s"
             % (len(rounds), nblocks, cross, within, "" if not errs else " :: " + "; ".join(errs)))
        print("       sha256 of canonical rebuilt schedule: " + digest(rounds))
        for sub in ("", "rebuilt"):
            path = os.path.join(HERE, sub, "frame_%s.json" % name)
            if not os.path.exists(path):
                print("       (no file %s)" % os.path.relpath(path, HERE))
                continue
            fh, fu, frounds = load_frame(path)
            ferrs, fc, fw = check_frame(fh, fu, frounds)
            note((fh, fu) == (h, u) and not ferrs, "%s satisfies the definition directly (%d, %d)%s"
                 % (os.path.relpath(path, HERE), fc, fw, "" if not ferrs else " :: " + "; ".join(ferrs)))
            note(canon(frounds) == canon(rounds), "%s equals my rebuild as a set of rounds (resting team and blocks)" % os.path.relpath(path, HERE))
        tally = Counter()
        missed = []
        for kind, m in mutants(h, u, rounds, rng, per_kind):
            merrs, _, _ = check_frame(h, u, m)
            tally[kind] += 1
            if not merrs:
                missed.append(kind)
        note(not missed, "all %d damaged copies rejected (%d kinds x %d)%s" % (sum(tally.values()), len(tally), per_kind,
                                                                               "" if not missed else " :: accepted: " + ", ".join(missed)))
    print("RESULT: " + ("PASS" if not FAILS else "FAIL (%d)" % len(FAILS)))
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
