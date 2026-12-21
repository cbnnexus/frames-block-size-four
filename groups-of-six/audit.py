"""Check the finite seed identities independently of expansion."""
from itertools import combinations,product
from collections import Counter
import sys,json
from pathlib import Path

def audit(u):
    m=u//2
    s=json.loads(Path(f'seed{u}.json').read_text())
    good=len(s)==2*m and u==2*m+1
    edges=Counter()
    for half in (s[:m],s[m:]):
        points=Counter()
        for block in half:
            good &= len(block)==4
            for x,c,i in block:
                good &= all(type(z)==int for z in (x,c,i)) and i in range(3)
                points[x,c]+=1
            for (x,c,i),(y,b,j) in combinations(block,2):
                d=(y-x)%u
                if c>b or (c==b and d>m):
                    d,c,b,i,j=u-d,b,c,j,i
                edges[c,b,d,(j-i)%3]+=1
        good &= points==Counter(product(range(1,u),range(2)))
    target=Counter((a,b,d,i) for a,b in [(0,0),(1,1),(0,1)]
                   for d in range(1,m+1 if a==b else u) for i in range(3))
    if not good or edges!=target:raise ValueError('invalid seed')
    print(u,'PASS',len(edges),'edge types')
for arg in sys.argv[1:]:audit(int(arg))
