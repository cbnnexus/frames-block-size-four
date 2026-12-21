"""Expand seed files to explicit rounds using Python 3."""
import json,sys
from pathlib import Path

def expand(u,seed):
    m=u//2
    if len(seed)!=2*m or u!=2*m+1: raise ValueError('wrong size')
    return [
        dict(off=t,groups=[
            [6*((x+t)%u)+3*c+(i+j)%3 for x,c,i in block]
            for block in seed[b*m:(b+1)*m] for j in range(3)])
        for t in range(u) for b in range(2)]

if __name__=='__main__':
    for arg in sys.argv[1:]:
        u=int(arg)
        seed=json.loads(Path(f'seed{u}.json').read_text())
        rounds=expand(u,seed)
        Path(f'rounds{u}.json').write_text('[\n'+',\n'.join(json.dumps(r,separators=(',',':')) for r in rounds)+'\n]\n')
