"""Check the finite identities, then count actual pairs in every round."""
from copy import deepcopy
from itertools import combinations, permutations, product
from math import gcd
from pathlib import Path
import re

from frames import read_recipe, rounds, starters

SIZES = (30, 66, 78, 114, 150, 174, 222, 246, 258, 282, 318, 330, 354, 534)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def identities(recipe):
    blocks, first, later = recipe
    require((len(blocks), len(first), len(later)) == (18, 6, 4), "table size")
    for rows in (first, later):
        require(sorted(k for row in rows for k, d in row) == list(range(3*len(rows))),
                "wrong block list")
        for row in rows:
            require(len(row) == 3 and all(0 <= d < 7 for k, d in row), "layout")
            slots = sorted(((x+d) % 7, c) for k, d in row for x, c, z, s in blocks[k])
            require(slots == list(product(range(1, 7), range(2))), "slot partition")
    tables = []
    expected = set(product(range(2), range(2), range(1, 7), range(3)))
    for start in (0, 6, 12):
        table = {}
        for block in blocks[start:start+6]:
            require(len(block) == len({p[0] for p in block}) == 4, "teams in block")
            for x, c, z, s in block:
                require(x in range(7) and c in range(2) and z in range(3)
                        and s in range(5) and (start != 12 or s == 0), "bad coordinate")
            for (x, c, z, s), (X, C, Z, S) in permutations(block, 2):
                label = c, C, (X-x) % 7, (Z-z) % 3
                require(label not in table, "repeated difference")
                table[label] = S-s
        require(set(table) == expected, "missing difference")
        tables.append(table)
    a, b, zero = tables
    require(a == b and all(1 <= abs(d) <= 4 for d in a.values()), "slope mismatch")
    require(set(zero.values()) == {0}, "zero layer")
    return a


def check_printed(table):
    text = Path(__file__).with_name("README.md").read_text(encoding="utf-8")
    rows = re.findall(r"^\| \(([01]),([01])\) \| ([1-6]) \| \((-?\d+), (-?\d+), (-?\d+)\) \|$", text, re.M)
    printed = {}
    for row in rows:
        c, f, dx, *values = map(int, row)
        for dz, value in enumerate(values):
            printed[c, f, dx, dz] = value
            printed[f, c, -dx % 7, -dz % 3] = -value
    require(len(rows) == 12 and printed == table, "printed slope table")


def compare_recipe(h, recipe, stream):
    """Decode actual point IDs. Recover pass, layout, block and shift by position."""
    q = h//6
    blocks, first, later = recipe
    for index, (rest, groups) in enumerate(stream):
        row, team = divmod(index, 7)
        require(team == rest, "team order")
        if row < 6:
            t, layout = 1, first[row]
        else:
            t, layout = 2+(row-6)//4, later[(row-6) % 4]
        for pos, group in enumerate(groups):
            b, off = divmod(pos, 3*q)
            k, shift = layout[b]
            factor = (t, -t, 0)[k//6]
            for p, (x, c, z, s) in zip(group, blocks[k]):
                if ((p//h - team - shift) % 7 != x or (p//(3*q)) % 2 != c
                        or (p//q - off//q) % 3 != z or (p - off) % q != s*factor % q):
                    raise ValueError("round differs from recipe")
        yield rest, groups


def check_starters(q, recipe):
    seen = set()
    count = 0
    for row in starters(q, recipe):
        count += 1
        require(sorted((x, c) for block in row for x, c, z, y in block)
                == list(product(range(1, 7), range(2))), "starter partition")
        for block in row:
            require(len(block) == 4, "starter block size")
            for (x, c, z, y), (X, C, Z, Y) in permutations(block, 2):
                require(x != X and 0 <= y < q and 0 <= z < 3, "starter coordinates")
                seen.add((c, C, (X-x) % 7, (Z-z) % 3, (Y-y) % q))
    require(count == 2*q and len(seen) == 72*q, "starter differences")


def check_schedule(h, stream):
    n = 7*h
    pairs = [bytearray(n) for _ in range(n)]
    degree = [0]*n
    rests = [0]*7
    count = 0
    for rest, groups in stream:
        require(type(rest) is int and 0 <= rest < 7, "resting team")
        require(len(groups) == 3*h//2, "round size")
        count += 1
        rests[rest] += 1
        present = bytearray(n)
        for group in groups:
            require(len(group) == 4, "block size")
            for p in group:
                if type(p) is not int or not 0 <= p < n or present[p] or p//h == rest:
                    raise ValueError("invalid seating")
                present[p] = 1
                degree[p] += 1
            for a, b in combinations(group, 2):
                if a//h == b//h or pairs[a][b]:
                    raise ValueError("teammates or repeated pair")
                pairs[a][b] = pairs[b][a] = 1
        require(present.count(1) == 6*h, "coverage")
    require(count == n//3 and rests == [h//3]*7, "rest counts")
    require(degree == [2*h]*n, "player degrees")
    for team in range(7):
        lo = team*h
        hi = lo+h
        target = b"\x01"*lo + bytes(h) + b"\x01"*(n-hi)
        for p in range(lo, hi):
            require(pairs[p] == target, "wrong pair counts")


def reject(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return
    raise RuntimeError("corruption accepted")


def damage_tests(h, recipe):
    rest, groups = next(rounds(h, recipe))
    reject(check_schedule, h, [(rest, groups[:-1])])
    reject(check_schedule, h, [((rest+1) % 7, groups)])
    reject(check_schedule, h, [(rest, groups), (rest, groups)])
    reject(check_schedule, h, [(rest, [groups[1]] + groups[1:])])
    # Swap two players on the same team in the first round only.
    # This preserves attendance, team patterns, rest counts and degrees.
    def changed():
        stream = rounds(h, recipe)
        hole, row = next(stream)
        a, b = row[:2]
        require(a[0]//h == b[0]//h and a[0] != b[0], "test precondition")
        row[:2] = [(b[0], *a[1:]), (a[0], *b[1:])]
        yield hole, row
        yield from stream
    reject(check_schedule, h, changed())


def main():
    recipe = read_recipe()
    check_printed(identities(recipe))
    bad = deepcopy(recipe)
    bad[0][0][0] = (0, 0, 0, 4)
    reject(identities, bad)
    bad = deepcopy(recipe)
    bad[1][0][0] = (6, 0)
    reject(identities, bad)
    print("PASS finite identities and two table damage tests")
    print("    h  players  rounds   fours/round    pairs once    teammate pairs absent")
    for h in SIZES:
        q = h//6
        require(6*q == h and q >= 5 and gcd(q, 6) == 1, "parameter")
        check_starters(q, recipe)
        check_schedule(h, compare_recipe(h, recipe, rounds(h, recipe)))
        damage_tests(h, recipe)
        print(f"{h:5} {7*h:8} {7*h//3:7} {3*h//2:13} {21*h*h:13} {7*h*(h-1)//2:24}", flush=True)
    print("PASS all schedules and five damage tests per size")


if __name__ == "__main__":
    main()
