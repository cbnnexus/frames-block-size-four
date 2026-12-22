"""Check a 4-frame directly, then independently develop its orbit certificate."""
from copy import deepcopy
from itertools import combinations, permutations
import json
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(items):
    require(len(items) == len(dict(items)), "duplicate JSON key")
    return dict(items)


def read(name):
    return json.loads(Path(__file__).with_name(name).read_text(encoding="utf8"),
                      object_pairs_hook=unique)


def array(a, length):
    require(type(a) is list and len(a) == length, f"expected array of length {length}")
    return a


def number(x, n):
    require(type(x) is int and 0 <= x < n, f"invalid index {x!r}")
    return x


def check(rounds, h=6, u=7):
    """No symmetry or prescribed round order. Inspect all unordered pairs."""
    n = h * u
    rests = [0] * u
    seen = set()
    # One bit per block. A pair meets in the intersection of its incidence masks.
    masks = [0] * n
    for r, row in enumerate(array(rounds, n // 3)):
        require(type(row) is dict and set(row) == {"off", "groups"}, "round fields")
        t = number(row["off"], u)
        rests[t] += 1
        present = []
        for b in array(row["groups"], (n - h) // 4):
            key = tuple(sorted(number(x, n) for x in array(b, 4)))
            require(key not in seen, "repeated block")
            bit = 1 << len(seen)
            seen.add(key)
            for x in key:
                present.append(x)
                masks[x] |= bit
        require(sorted(present) == [x for x in range(n) if x // h != t],
                f"round {r} fails partition")
    require(rests == [h // 3] * u, "unequal rests")
    totals = [0, 0]
    for x, y in combinations(range(n), 2):
        count = (masks[x] & masks[y]).bit_count()
        require(count == int(x // h != y // h), f"pair {x},{y} met {count} times")
        totals[count] += 1
    return len(rounds), len(seen), totals[1], totals[0]


def action(gens):
    # Simultaneous permutations on 42 points and 14 rounds.
    generators = []
    for name in ("s1", "tau"):
        p = array(gens[name + "_pt"], 42)
        d = array(gens[name + "_rd"], 14)
        g = tuple(number(x, 42) for x in p) + tuple(42 + number(x, 14) for x in d)
        require(len(set(g)) == 56, "non-bijection")
        require(all(p[x] // 6 == d[r] // 2 for r in range(14)
                    for x in range(42) if x // 6 == r // 2), "hole mismatch")
        generators.append(g)
    group = {tuple(range(56))}
    todo = list(group)
    while todo:
        a = todo.pop()
        for g in generators:
            b = tuple(g[x] for x in a)
            if b not in group:
                group.add(b)
                require(len(group) <= 12, "too many elements")
                todo.append(b)
    # Restriction to teams 1 through 4 identifies the group with A4.
    even = {p for p in permutations(range(1, 5))
            if sum(x > y for x, y in combinations(p, 2)) % 2 == 0}
    image = {tuple(g[6*t] // 6 for t in range(1, 5)) for g in group}
    require(len(group) == 12 and image == even, "not faithful A4")
    require({g[0] // 6 for g in group} == {0, 5, 6}, "second team orbit")
    return group


def compare(rows, seed):
    require((seed["type"], seed["h"], seed["u"], seed["group"]["order"])
            == ("6^7", 6, 7, 12), "wrong parameters")
    group = action(seed["group"]["generators"])
    expected = set()
    sizes = []
    for entry in array(seed["base_blocks"], 12):
        r = number(entry["round"], 14)
        require(number(entry["off"], 7) == r // 2, "wrong seed hole")
        b = [number(x, 42) for x in array(entry["block"], 4)]
        orbit = {(g[42+r]-42, tuple(sorted(g[x] for x in b))) for g in group}
        sizes.append(len(orbit))
        require(len(orbit) == number(entry["orbit_size"], 13), "wrong orbit size")
        require(expected.isdisjoint(orbit), "orbit overlap")
        expected.update(orbit)
    require(sorted(sizes) == [6]*3 + [12]*9, "orbit sizes")
    actual = {(r, tuple(sorted(b))) for r, row in enumerate(rows) for b in row["groups"]}
    require(all(row["off"] == r // 2 for r, row in enumerate(rows))
            and expected == actual, "development mismatch")


def rejected(f, *args, reason=""):
    try:
        f(*args)
    except ValueError as e:
        require(str(e).startswith(reason), f"unexpected rejection: {e}")
        return
    raise RuntimeError("accepted corrupted input")


def tests(rows, seed):
    # A second valid schedule under relabelling must pass, but not match this seed.
    other = deepcopy(rows)
    for row in other:
        for b in row["groups"]:
            b[:] = [1-x if x < 2 else x for x in b]
    check(other)
    rejected(compare, other, seed, reason="development mismatch")
    # Preserve each partition and all block team sets, disturb pair counts.
    trial = deepcopy(rows)
    swaps = 0
    for row in trial:
        for a, b in combinations(row["groups"], 2):
            for i in range(4):
                for j in range(4):
                    if a[i] // 6 == b[j] // 6:
                        a[i], b[j] = b[j], a[i]
                        rejected(check, trial, reason="pair ")
                        a[i], b[j] = b[j], a[i]
                        swaps += 1
    require(swaps == 1260, "swap count")
    rejected(check, rows[:-1])
    for value in (False, 6.0, "6", -1, 42, 16, 7):
        bad = deepcopy(rows)
        bad[0]["groups"][0][0] = value
        rejected(check, bad)
    for field, value in (("off", 1), ("groups", rows[0]["groups"][1:])):
        bad = deepcopy(rows)
        bad[0][field] = value
        rejected(check, bad)
    for key in ("tau_pt", "s1_rd"):
        bad = deepcopy(seed)
        g = bad["group"]["generators"][key]
        g[0] = g[1]
        rejected(compare, rows, bad)
    bad = deepcopy(seed)
    bad["base_blocks"][0]["block"][0] = 7
    rejected(compare, rows, bad)
    print(f"Accepted relabelling. Rejected all {swaps} swaps and other corruptions.")


if __name__ == "__main__":
    rows = read("frame_6_7.json")
    seed = read("seed_6_7.json")
    print("rounds, distinct blocks, pairs once, pairs absent:", check(rows))
    compare(rows, seed)
    print("Faithful A4, 12 disjoint orbits, exact agreement by round.")
    tests(rows, seed)
