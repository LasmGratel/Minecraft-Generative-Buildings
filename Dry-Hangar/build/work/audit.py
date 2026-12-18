"""Sanity checks on the physical structure, distinct from the binary read-back."""
import sys,json
from pathlib import Path
from collections import deque,Counter
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src.parents[2]/'Wolfsburg-Kanalwerk'/'work'/'lib'))
import numpy as np
g=np.load(src/'grid.npy');p=json.loads((src/'palette.json').read_text())
solid=~np.isin(g,[j for j,(b,q) in enumerate(p) if b in ('minecraft:air','minecraft:light')])
start=int(solid[:5].sum())
coords=set(map(int,np.flatnonzero(solid[5:])))
ny,nz,nx=g.shape
plane=nx*nz
def loc(i):
    y,m=divmod(i,plane);z,x=divmod(m,nx)
    return x,y+5,z
unsupported=[]
while coords:
    init=coords.pop()
    q=[init]
    above=True;items=[]
    while q:
        i=q.pop();items.append(i)
        if i<plane:above=False
        for d in (1,-1,nx,-nx,plane,-plane):
            j=i+d
            if j in coords:
                if abs(d)==1 and j//nx!=i//nx or abs(d)==nx and j//plane!=i//plane:continue
                coords.remove(j);q.append(j)
    if above:
        names=Counter()
        for i in items:
            x,y,z=loc(i);names[p[g[y,z,x]][0]]+=1
        unsupported.append((list(map(loc,items[:4])),dict(names)))
print('unsupported',len(unsupported),unsupported[:7])
def target(x,y,z):return p[g[y,z,x]]
pairs=0
for j,(name,pr) in enumerate(p):
    a=dict(pr)
    if 'half' not in a or not name.endswith('_door'):continue
    for y,z,x in np.argwhere(g==j):
        other=target(x,y+(1 if a['half']=='lower' else -1),z)
        assert other[0]==name and dict(other[1])=={**a,'half':('lower' if a['half']=='upper' else 'upper')},(name,pr,x,y,z,other)
        pairs+=int(a['half']=='lower')
print('door pairs',pairs)
print('all foundation and floor blocks',start)
assert start==5*nx*nz
assert not unsupported
