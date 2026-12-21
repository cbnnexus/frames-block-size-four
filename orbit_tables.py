"""Print and check the short tables of orbit indices in PROOF.md."""
from itertools import combinations, product
from pathlib import Path
import json


def permutation(entries, n):
    if sorted(entries) != list(range(n)):
        raise ValueError(f"expected permutation of 0 through {n-1}")


def display(blocks, point, pair, split=False):
    pts, dif = [], []
    for i, block in enumerate(blocks):
        p = list(map(point, block))
        d = [pair(x, y) for x, y in combinations(block, 2)]
        print(f"{i:2d}   " + " ".join(f"{x:2d}" for x in p) +
              "   |   " + " ".join(f"{x:2d}" for x in d))
        pts.extend(p)
        dif.extend(d)
    if split:
        permutation(pts[:12], 12)
        permutation(pts[12:], 12)
        permutation(dif, 36)
    else:
        permutation(pts, 44)
        permutation(dif, 66)


def first(recipe):
    mod = (4, 4, 3, 3, 3)
    def sub(p, q):
        return tuple((x-y) % n for x,y,n in zip(p, q, mod))
    def orbit(p):
        for _ in range(3):
            a,b,x,y,z = p
            yield tuple(p)
            p = -b % 4, (a-b) % 4, (x+y) % 3, (y+z) % 3, z
    def P(p):
        return min((a,b,y,z) for a,b,x,y,z in orbit(p))
    def D(p):
        return min(min(v, sub((0,)*5, v)) for v in orbit(p))
    active = [p for p in product(*map(range, mod)) if p[0]%2 or p[1]%2 or p[4]]
    points = sorted(set(map(P, active)))
    diffs = sorted(set(map(D, active)))
    display(recipe["starters"], lambda p: points.index(P(p)),
            lambda p,q: diffs.index(D(sub(p,q))))


def second(recipe):
    q = recipe["u"]
    if q == 23:
        squares = {a*a % 23 for a in range(1, 23)}
        def field(a): return a
        def sub(a, b): return (a-b) % 23
    else:
        # Direct polynomial squaring with t^3 = t-1 and t^4 = t^2-t.
        def square(a,b,c):
            return ((a*a-2*b*c) % 3, (2*a*b+2*b*c-c*c) % 3, (b*b+2*a*c+c*c) % 3)
        squares = {square(*p) for p in product(range(3), repeat=3)} - {(0,0,0)}
        def field(a): return tuple(a)
        def sub(a,b): return tuple((x-y) % 3 for x,y in zip(a,b))
    def point(p):
        r,a,h,c = p
        return 6*c + 3*(field(a) not in squares) + h[r]
    def pair(p, q):
        _,a,(x,y),c = p
        _,b,(u,v),d = q
        if a == b:
            raise ValueError("same hole")
        if sub(a,b) not in squares:
            if sub(b,a) not in squares:
                raise ValueError("unorientable pair")
            return pair(q, p)
        return 18*c + 9*d + 3*((x-u)%3) + (y-v)%3
    blocks = [[(r,*p) for p in B] for r in (0,1) for B in recipe[f"P{r}_starters"]]
    display(blocks, point, pair, split=True)


if __name__ == "__main__":
    for key, recipe in json.loads(Path("recipes.json").read_text(encoding="utf-8")).items():
        print(key)
        (first if recipe["h"] == 36 else second)(recipe)

