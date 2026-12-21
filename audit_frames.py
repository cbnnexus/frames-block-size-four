"""Independent finite certificate check. Python 3.10+, standard library only.
Run from the directory containing PROOF.md and recipes.json. With --compare
also check the expanded frames. With --write emit JSON in a new rebuilt/.
"""
from collections import Counter
from itertools import combinations, product
from pathlib import Path
import argparse
import json
import re


def need(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    def unique(pairs):
        obj = dict(pairs)
        need(len(obj) == len(pairs), "duplicate JSON key")
        return obj
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)


def label(x, n):
    return type(x) is int and 0 <= x < n


def verify(data, h, u):
    """Check from the definition. No assumption about order or symmetry."""
    n = h * u
    need(type(data) is dict and set(data) == {"h", "u", "rounds"}, "schema")
    for field, value in [("h", h), ("u", u)]:
        need(type(data[field]) is int and data[field] == value, "wrong parameters")
    rounds = data["rounds"]
    need(type(rounds) is list and len(rounds) * 3 == n, "round count")
    roster = range(n)
    rests, played, meetings = Counter(), Counter(), Counter()
    for row in rounds:
        need(type(row) is dict and set(row) == {"hole", "blocks"}, "round fields")
        g, blocks = row["hole"], row["blocks"]
        need(label(g, u), "hole label")
        rests[g] += 1
        need(type(blocks) is list and len(blocks) * 4 == n - h, "block count")
        present = []
        for group in blocks:
            need(type(group) is list and len(group) == 4, "group size")
            need(all(label(x, n) for x in group), "person label")
            need(len({x // h for x in group}) == 4, "repeated team")
            present.extend(group)
            meetings.update(combinations(sorted(group), 2))
        need(sorted(present) == [x for x in roster if x // h != g], "partition")
        played.update(present)
    need(all(3 * rests[g] == h for g in range(u)), "rest count")
    need(all(3 * played[x] == n - h for x in roster), "appearance count")
    for x, y in combinations(roster, 2):
        need(meetings[x, y] == int(x // h != y // h), f"pair {x},{y}")
    return len(meetings)


def negative_tests(data, h, u):
    first = data["rounds"][0]
    a, *tail = first["blocks"]
    j, k = next((i, k) for i, b in enumerate(tail) for k, x in enumerate(b)
                if x // h == a[0] // h)
    b = tail[j]

    def damage(x, y, expected):
        groups = [list(a), *tail]
        groups[j + 1] = list(b)
        groups[0][0], groups[j + 1][k] = x, y
        bad = dict(data, rounds=[dict(first, blocks=groups)] + data["rounds"][1:])
        try:
            verify(bad, h, u)
        except ValueError as exc:
            need(str(exc).startswith(expected), f"unexpected rejection {exc}")
            return
        raise ValueError("accepted damaged frame")

    # Swapping two teammates preserves even the team list in each block.
    damage(b[k], a[0], "pair ")
    damage(b[k], b[k], "partition")
    for invalid in (-1, h * u, False, float(a[0])):
        damage(invalid, b[k], "person label")


def big_team(recipe):
    # Lexicographic enumeration by hole, then coordinates inside it.
    four, three = range(4), range(3)
    points = product(four, four, three, three, three)
    def key(p):
        a, b, x, y, z = p
        return a % 2, b % 2, z, a, b, x, y
    code = {p: i for i, p in enumerate(sorted(points, key=key))}
    def orbit(p):
        a, b, x, y, z = p
        need(p in code, "starter outside G")
        return (p, (-b % 4, (a-b) % 4, (x+y) % 3, (y+z) % 3, z),
                ((b-a) % 4, -a % 4, (x+2*y+z) % 3, (y+2*z) % 3, z))
    seeds = [block for B in recipe["starters"] for block in zip(*(orbit(tuple(p)) for p in B))]
    need(len(seeds) == 33, "starter count")
    for i, j, k, l in product(four, four, three, three):
        groups = [[code[(a+i) % 4, (b+j) % 4, (x+s) % 3, (y+k) % 3, (z+l) % 3]
                   for a, b, x, y, z in B] for s in three for B in seeds]
        yield dict(hole=code[i, j, 0, k, l] // 36, blocks=groups)


def small_team(recipe, q):
    # For q=27 multiply by t twice per step, using t^3 = t - 1.
    three = range(3)
    field = list(product(three, repeat=3)) if q == 27 else list(range(q))
    def t(p):
        x, y, z = p
        return -z % 3, (x+z) % 3, y
    def scaled(a):
        if q == 23:
            need(label(a, q) and a, "invalid field element")
            return [(a*m*m) % 23 for m in range(1, 12)]
        p = tuple(a)
        need(p in field[1:], "invalid field element")
        values = []
        for _ in range(13):
            values.append(p)
            p = t(t(p))
        need(p == tuple(a) and len(set(values)) == 13, "square orbit")
        return values
    def translated(a, offset):
        if q == 23:
            return (a + offset) % q
        return field.index(tuple((x+y) % 3 for x, y in zip(a, offset)))
    for r in (0, 1):
        base = []
        for B in recipe[f"P{r}_starters"]:
            columns = []
            for a, (x, y), c in B:
                need(label(x, 3) and label(y, 3) and label(c, 2), "starter coordinates")
                columns.append([(v, x, y, c) for v in scaled(a)])
            base.extend(zip(*columns))
        need(len(base)*2 == 3*(q-1), "starter count")
        for hole, shift in product(range(q), three):
            groups = []
            for s in three:
                i, j = (s, shift) if r else (shift, s)
                for block in base:
                    groups.append([18*translated(v, field[hole]) + 9*c
                                   + 3*((x+i) % 3) + (y+j) % 3 for v, x, y, c in block])
            yield dict(hole=hole, blocks=groups)


def compare_tables(proof, recipe, h, u):
    if h == 36:
        lines = [line for line in proof.splitlines() if re.match(r"^\| \$\d+\$ \|", line)]
        source = recipe["starters"]
    else:
        part = proof.split("#### Starter blocks for $18^{" + str(u) + "}$")[1].split("####")[0]
        lines = [line for line in part.splitlines() if line.strip().startswith("- $B_{")]
        source = recipe["P0_starters"] + recipe["P1_starters"]
    need(len(lines) == len(source) == (11 if h == 36 else 6), "table size")
    for i, (line, block) in enumerate(zip(lines, source)):
        if h == 36:
            values = [list(map(int, re.findall(r"\d+", p))) for p in re.findall(r"\(([^()]*)\)", line)]
            need(line.startswith("| $" + str(i) + "$ |"), "index")
        else:
            need("B_{" + f"{i//3},{i%3}" + "}" in line, "round family")
            values = [[int(a) if u == 23 else list(map(int, a)), [int(x), int(y)], int(c)]
                      for a,x,y,c in re.findall(r"\((\d+),\((\d),(\d)\),(\d)\)", line)]
        need(len(values) == 4 and json.dumps(values) == json.dumps(block), f"starter {i}")


def canonical(data):
    return sorted((row["hole"], sorted(sorted(group) for group in row["blocks"]))
                  for row in data["rounds"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compare", action="store_true")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    recipes = read(Path("recipes.json"))
    proof = Path("PROOF.md").read_text(encoding="utf-8")
    if args.write:
        Path("rebuilt").mkdir()
    for h, u in [(36,12), (18,23), (18,27)]:
        key = f"frame_{h}_{u}"
        recipe = recipes[key]
        need((recipe["h"],recipe["u"]) == (h,u), "recipe")
        compare_tables(proof, recipe, h, u)
        rows = list(big_team(recipe) if h == 36 else small_team(recipe, u))
        frame = dict(h=h, u=u, rounds=rows)
        cross = verify(frame, h, u)
        negative_tests(frame, h, u)
        filename = Path(key + ".json")
        if args.compare:
            supplied = read(filename)
            verify(supplied, h, u)
            need(canonical(frame) == canonical(supplied), f"{key} mismatch")
        if args.write:
            (Path("rebuilt") / filename).write_text(json.dumps(frame, separators=(",",":")), encoding="utf-8")
        print(f"{h}^{u} passed: {len(rows)} rounds, {sum(len(r['blocks']) for r in rows)} blocks,"
              f" {cross} cross pairs, {u*h*(h-1)//2} within pairs, six mutations rejected"
              + (", supplied file matches" if args.compare else ""))


if __name__ == "__main__":
    main()

