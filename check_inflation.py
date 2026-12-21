"""Independent verification of the corollary. Python 3.10+, standard library."""
from itertools import combinations, product
from math import comb, gcd
from pathlib import Path
import json
import sys


def require(condition, message):
    if not condition:
        raise ValueError(message)


def recount():
    # Stinson 4.1(2d), intersected with h = 18m for m >= 4, m not 6 or 10.
    exclusions = {66, 78, 114, 150, 174, 222, 246, 258, 282, 318, 330, 354, 534}
    cases = {(h, u) for h in range(42, 11239) for u in (23, 27)
             if h % 12 == 6 and h not in exclusions and h % 18 == 0
             and h // 18 >= 4 and h // 18 not in (6, 10)}
    require(cases == set(product(range(90, 11239, 36), (23, 27))), "range")
    overlap = set()
    for h, u in cases:
        g = h // 3
        # All g >= 30 here. Only (50,27) could be on Forbes' list for these u.
        if g * (u - 1) % 4 == 0 and g*g*u*(u - 1) % 20 == 0 and (g, u) != (50, 27):
            overlap.add((h, u))
    require(overlap == {(h, u) for h, u in cases if (h // 18) % 5 == 0}, "Forbes")
    counts = len(cases), len(overlap), len(cases - overlap)
    require(counts == (620, 124, 496), "counts")
    print("Survey intersection, direct Forbes overlap, difference:", *counts)


def transversal(m):
    """Return m parallel classes, checking all ten two-column projections."""
    require(m > 0 and (gcd(m, 6) == 1 or m == 9), "unsupported multiplier")
    classes = [[] for _ in range(m)]
    for i, j in product(range(m), repeat=2):
        if m == 9:
            # a + bt has label a + 3b in F_3[t]/(t^2+1).
            a, b, d, e = i % 3, i // 3, j % 3, j // 3
            def label(x, y):
                return x % 3 + 3 * (y % 3)
            c = label(a - e, b + d)  # i + t*j
            block = i, j, label(a + d, b + e), label(a - d, b - e)
        else:
            c = (i + 3*j) % m
            block = i, j, (i+j) % m, (i+2*j) % m
        classes[c].append(block)
    rows = [block + (c,) for c, group in enumerate(classes) for block in group]
    target = set(product(range(m), repeat=2))
    for r, s in combinations(range(5), 2):
        require({(row[r], row[s]) for row in rows} == target, "bad projection")
    return classes


def inflate(base, classes):
    """Stream whole rounds. Copy a of person x has label m*x+a."""
    m = len(classes)
    for original in base:
        for group in classes:
            blocks = [[m*x+i, m*y+j, m*z+k, m*w+l]
                      for x, y, z, w in original["blocks"] for i, j, k, l in group]
            yield {"hole": original["hole"], "blocks": blocks}


def check(h, u, rounds):
    n = h*u
    rest = [0]*u
    plays = [0]*n
    # Row x holds one byte per unordered pair {x,y}, y < x.
    pairs = [bytearray(x) for x in range(n)]
    nr = nb = 0
    for rd in rounds:
        nr += 1
        hole, blocks = rd["hole"], rd["blocks"]
        require(type(hole) is int and 0 <= hole < u, "hole")
        require(4*len(blocks) == n-h, "round size")
        rest[hole] += 1
        active = bytearray(n)
        for block in blocks:
            nb += 1
            require(len(block) == 4, "block size")
            for x in block:
                if type(x) is not int or not 0 <= x < n or active[x]:
                    raise ValueError("label or duplicate")
                active[x] = 1
                plays[x] += 1
            for x, y in combinations(sorted(block, reverse=True), 2):
                if pairs[x][y]:
                    raise ValueError("pair repeated")
                pairs[x][y] = 1
        require(active == b'\1'*(h*hole) + bytes(h) + b'\1'*(n-h*(hole+1)), "coverage")
    require(3*nr == n and 12*nb == n*(n-h), "totals")
    require(all(3*r == h for r in rest), "rests")
    require(all(3*p == n-h for p in plays), "attendance")
    for x, row in enumerate(pairs):
        # Lower labels up to the start of x's team, then lower teammates.
        require(row == b'\1'*(x//h*h) + bytes(x % h), "pair multiplicity")
    print(f"{h}^{u}: {nr} rounds, {nb} blocks, {comb(u,2)*h*h} pairs once,"
          f" {u*comb(h,2)} pairs never")


def damaged(rounds, mode):
    first = next(rounds)
    a, b = first["blocks"][:2]
    if mode == "swap":
        # Same original person, different copies. Every total is preserved.
        a[0], b[0] = b[0], a[0]
    elif mode == "hole":
        first["hole"] = 1 - first["hole"] % 2
    elif mode == "label":
        a[0] = -1
    yield first
    yield from rounds


def main():
    recount()
    for u in (23, 27):
        data = json.loads(Path(__file__).with_name(f"frame_18_{u}.json").read_bytes())
        require(type(data["h"]) is int and type(data["u"]) is int and
                (data["h"], data["u"]) == (18, u), "base parameters")
        base = data["rounds"]
        check(18, u, base)
        for m in (list(map(int, sys.argv[1:])) or [5, 7, 9, 11]):
            classes = transversal(m)
            check(18*m, u, inflate(base, classes))
            if m > 1:
                for mode, expected in (("swap", "pair repeated"), ("hole", "coverage"),
                                       ("label", "label or duplicate")):
                    try:
                        check(18*m, u, damaged(inflate(base, classes), mode))
                    except ValueError as error:
                        require(str(error) == expected, "unexpected failure")
                    else:
                        raise RuntimeError(f"accepted damage: {mode}")
    print("All checks passed, including damage tests.")


if __name__ == "__main__":
    main()
