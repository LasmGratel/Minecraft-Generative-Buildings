
from pathlib import Path
import sys,json,collections
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[2]/'Wolfsburg-Kanalwerk'/'work'/'lib'))
import numpy as np
root=Path(sys.argv[1])
w=np.load(root/'grid.npy');p=json.loads((root/'palette.json').read_text())
tally=collections.defaultdict(list)
dmap=dict(north=(0,-1),south=(0,1),east=(1,0),west=(-1,0))
for j,(name,v) in enumerate(p):
    props=dict(v)
    b=name.split(':')[-1]
    if name.startswith(('yuushya:','rechiseled:')) or b=='sea_lantern':continue
    if b.endswith(('_wall_sign','ladder','wall_torch')):
        dx,dz=dmap[props['facing']];dx=-dx;dz=-dz;dy=0
    elif b in ('lantern','soul_lantern') and props['hanging']=='true':dx=dz=0;dy=1
    elif b.endswith(('carpet','torch','_bed','_door','_candle','rail','lantern','pressure_plate','azalea','pot','lectern','cake','scaffolding','gravel','sand')) or b.startswith('potted_'):
        dx=dz=0;dy=-1
    else:continue
    for y,z,x in np.argwhere(w==j):
        y,z,x=map(int,(y,z,x))
        if not w[y+dy,z+dz,x+dx]:tally[b].append((x,y,z))
        if b.endswith('_bed'):
            xx,zz=dmap[props['facing']]
            if props['part']=='head':xx=-xx;zz=-zz
            nn,st=p[w[y,z+zz,x+xx]]
            if nn!=name or dict(st)['part']==props['part']:tally['broken bed'].append((x,y,z))
print('Floor, wall and ceiling support checks:')
for k,m in tally.items():print(k,len(m),m[:20])
print('Materials:')
print(' '.join(sorted(set(s[0] for s in p if s[0].startswith('yuushya')))))

