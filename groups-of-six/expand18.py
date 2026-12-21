"""Expand and audit the two 18-player schedules using only the standard library."""
from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path

TRITS = range(3)


def require(ok, what):
    if not ok:
        raise ValueError(what)


def expand18(u, seed):
    m = u // 2
    require(u in (23, 27) and type(seed) is list and len(seed) == 6*m, 'seed size')
    edges = Counter()
    for s in range(6):
        cells = set()
        for block in seed[s*m:(s+1)*m]:
            require(type(block) is list and len(block) == 4, 'four')
            for p in block:
                require(type(p) is list and len(p) == 4 and all(type(t) is int for t in p), 'point')
                x, c, a, b = p
                require(0 < x < u and c in (0, 1) and a in TRITS and b in TRITS, 'range')
                cells.add((x, c))
            require(len({p[0] for p in block}) == 4, 'repeated team')
            for (x,c,a,b), (y,d,e,f) in combinations(block, 2):
                if c > d or (c == d and (y-x) % u > m):
                    x,c,a,b,y,d,e,f = y,d,e,f,x,c,a,b
                edges[c,d,(y-x) % u,(e-a) % 3,(f-b) % 3] += 1
        require(cells == set(product(range(1,u), range(2))), 'cells')
    target = Counter((c,d,k,i,j) for c,d in ((0,0),(1,1),(0,1))
                     for k in range(1, m+1 if c == d else u)
                     for i,j in product(TRITS, repeat=2))
    require(edges == target, 'edge differences')
    return [
        dict(off=t, groups=[
            [18*((x+t) % u) + 9*c + 3*((a+i) % 3) + (b+j) % 3 for x,c,a,b in block]
            for block in seed[s*m:(s+1)*m] for i,j in product(TRITS, repeat=2)])
        for t in range(u) for s in range(6)]


if __name__ == '__main__':
    from check import verify
    for u in (23, 27):
        seed = json.loads(Path(f'wide{u}.json').read_text())
        rounds = expand18(u, seed)
        print(f'18^{u} rounds, fours, cross pairs', verify(rounds, u, 18))
        Path(f'rounds18_{u}.json').write_text(
            '[\n' + ',\n'.join(json.dumps(r,separators=(',',':')) for r in rounds) + '\n]\n')
