"""Verify a frame directly from its rounds. No search or group operations."""
import json, sys
from collections import Counter
from itertools import combinations
from copy import deepcopy

def need(ok, why):
    if not ok:
        raise ValueError(why)

def verify(rounds, u, h=6):
    n = u*h
    need(h%3==0 and (n-h)%4==0 and type(rounds)==list and len(rounds)==n//3, 'parameters or rounds')
    players = set(range(n))
    pairs, rests, apps = Counter(), Counter(), Counter()
    for r in rounds:
        need(type(r)==dict and set(r)=={'off','groups'}, 'bad round')
        t, groups = r['off'], r['groups']
        need(type(t)==int and 0<=t<u, 'team number')
        rests[t]+=1
        need(type(groups)==list and len(groups)==(n-h)//4, 'group count')
        seen=set()
        for g in groups:
            need(type(g)==list and len(g)==4 and all(type(x)==int and x in players for x in g), 'bad four')
            need(len({x//h for x in g})==4, 'teammates')
            seen.update(g)
            apps.update(g)
            pairs.update(combinations(sorted(g),2))
        need(seen==players-set(range(t*h,t*h+h)), 'partition')
    need(rests==Counter({i:h//3 for i in range(u)}),'rests')
    need(apps==Counter({x:h*(u-1)//3 for x in players}),'appearances')
    for x,y in combinations(range(n),2):
        need(pairs[x,y]==int(x//h!=y//h), f'pair {x},{y}')
    return len(rounds), sum(len(r['groups']) for r in rounds), len(pairs)

def control():
    # Lines through (0,0) give the teams of the punctured affine plane of order 4.
    def mul(a,b):
        z=(a if b&1 else 0) ^ (2*a if b&2 else 0)
        return z^7 if z&4 else z
    def line(m,b):
        return [(x,mul(m,x)^b) if m<4 else (b,x) for x in range(4)]
    label={p:3*m+i for m in range(5) for i,p in enumerate(line(m,0)[1:])}
    return [dict(off=m,groups=[[label[p] for p in line(m,b)] for b in (1,2,3)]) for m in range(5)]

def tests(rs,u,h):
    print('PASS rounds, fours, cross pairs', verify(rs,u,h))
    def reject(x, prefix=''):
        try: verify(x,u,h)
        except ValueError as e:
            if str(e).startswith(prefix): return
            raise
        raise RuntimeError('accepted corruption')
    reject(rs[:-1])
    for v in (-1,u*h,False,1.0,'1'):
        x=deepcopy(rs)
        x[0]['groups'][0][0]=v
        reject(x)
    x=deepcopy(rs)
    x[0]['off']=x[-1]['off'] if x[-1]['off']!=x[0]['off'] else (x[0]['off']+1)%u
    reject(x)
    x=deepcopy(rs)
    a,b=x[0]['groups'][:2]
    i,j=next((i,j) for i in range(4) for j in range(4) if a[i]//h==b[j]//h)
    a[i],b[j]=b[j],a[i]
    reject(x,'pair ')
    print('PASS damaged schedules rejected, including within-team swap across two fours')

if __name__=='__main__':
    tests(control(),5,3)
    for path in sys.argv[1:]:
        with open(path) as f: rs=json.load(f)
        tests(rs,len(rs)//2,6)
