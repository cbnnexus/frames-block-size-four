"""Construct the inflations in INFLATION.md. Python 3.9+, standard library."""
from itertools import combinations
from math import gcd, prod
from pathlib import Path
import json
import sys

from expand import expand
from expand18 import expand18, require

ROOT = Path(__file__).resolve().parent
SMALL = (30, 66, 78, 114, 150, 174, 222, 246, 258, 282, 318, 330, 354, 534)


def factorization(u, h):
    """Return the starting hole size and successive multipliers."""
    require(u in (23, 27, 39, 47) and type(u) is int, 'unsupported team count')
    require(type(h) is int and h > 0 and h % 12 == 6, 'need h = 6 mod 12')
    n, e = h // 6, 0
    while n % 3 == 0:
        e += 1
        n //= 3
    require(u in (23, 27) or e == 0, 'use a multiplier coprime to 3 for 39 or 47 teams')
    return (18 if e % 2 else 6), [9] * (e // 2) + ([n] if n > 1 else [])


def labels(m, r, t):
    """For one old block, the four clone numbers in subround r and row t."""
    if m == 9:
        # a + b*i in F_9, i^2 = -1, encoded as a + 3*b
        x, y = t % 3, t // 3
        a, b = r % 3, r // 3
        return [t, (x+a)%3 + 3*((y+b)%3), (x-a)%3 + 3*((y-b)%3),
                (x-b)%3 + 3*((y+a)%3)]
    return [(t + j*r) % m for j in range(4)]


def multiply(rounds, m):
    require(m == 9 or (m >= 5 and gcd(m, 6) == 1), 'invalid multiplier')
    for old in rounds:
        for r in range(m):
            rows = [labels(m, r, t) for t in range(m)]
            yield dict(off=old['off'], groups=[
                [m*x + d for x,d in zip(block,row)]
                for block in old['groups'] for row in rows])


def schedule(u, h):
    """Iterate over whole rounds. Large instances can contain billions of blocks."""
    base, factors = factorization(u, h)
    path = ROOT / (f'wide{u}.json' if base == 18 else f'seed{u}.json')
    seed = json.loads(path.read_text(encoding='utf-8'))
    rounds = (expand18 if base == 18 else expand)(u, seed)
    for m in factors:
        rounds = multiply(rounds, m)
    return iter(rounds)


def check_cases():
    from check import verify
    c = {(h,u) for h in SMALL for u in (23,27,39,47)}
    d = {(h,u) for h in range(42,11239,12) if h not in SMALL for u in (23,27)}
    require((len(c),len(d),len(c|d)) == (56,1842,1898), 'list count')
    for h,u in c|d:
        base, factors = factorization(u,h)
        require(base*prod(factors) == h and (base == 6 or u in (23,27)), 'factorization')
        for m in factors:
            if m != 9:
                require(all(gcd(j,m) == 1 for j in (1,2,3)), 'slope differences')
    print('Checked 56 cases in (2c) and 1842 in (2d) by factorization')
    for m in (5,7,9,25,55):
        rows = []
        for r in range(m):
            part = [labels(m,r,t) for t in range(m)]
            require(all(sorted(col) == list(range(m)) for col in zip(*part)), 'partition')
            rows.extend(part)
        for i,j in combinations(range(4),2):
            require(len({(row[i],row[j]) for row in rows}) == m*m, 'clone pair')
    print('Checked all local partitions and pairs for factors 5, 7, 9, 25, 55')
    for u,h in ((23,18),(27,18),(39,30),(47,30),(23,54),(27,90)):
        print(f'{h}^{u} rounds, fours, cross pairs', verify(list(schedule(u,h)), u, h))


if __name__ == '__main__':
    if len(sys.argv) == 1:
        check_cases()
    elif len(sys.argv) == 3:
        u,h = map(int,sys.argv[1:])
        for rnd in schedule(u,h):
            print(json.dumps(rnd,separators=(',',':')))
    else:
        raise SystemExit('Usage: python inflate.py [u h]')
