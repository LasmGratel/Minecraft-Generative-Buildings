
"""Read the exported structure independently and compare it with the design grid."""
from pathlib import Path
from collections import Counter
import json,sys
from hashlib import sha256
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'Wolfsburg-Kanalwerk'/'work'/'lib'))
import numpy as np
import nbtlib
p=here.parent/'north_anna_power_station.nbt'
data=nbtlib.load(p,gzipped=True)
assert list(map(int,data['size']))==[224,60,190] and data['DataVersion']==3955
assert len(data['entities'])==0
palette=[(str(i['Name']),tuple(sorted((str(k),str(v)) for k,v in i.get('Properties',{}).items()))) for i in data['palette']]
design=json.loads((here/'work'/'palette.json').read_text())
lookup={(n,tuple(map(tuple,k))):i for i,(n,k) in enumerate(design)}
back=[lookup[k] for k in palette]
matches=np.zeros((60,190,224),np.uint16)
seen=np.zeros(matches.shape,bool)
counts=Counter()
for block in data['blocks']:
    x,y,z=map(int,block['pos'])
    assert 0<=x<224 and 0<=y<60 and 0<=z<190 and not seen[y,z,x]
    seen[y,z,x]=1
    b=int(block['state'])
    assert 0<=b<len(palette)
    matches[y,z,x]=back[b]
    if 'nbt' in block:
        assert palette[b][0].endswith('_wall_sign')
        assert block['nbt']['id']=='minecraft:sign'
        for side in ['front_text','back_text']:
            assert len(block['nbt'][side]['messages'])==4
            for m in block['nbt'][side]['messages']:json.loads(m)
        counts['signs']+=1
assert np.array_equal(matches,np.load(here/'work'/'grid.npy'))
solid_count=int(np.count_nonzero(matches))
counts.update(placements=len(data['blocks']),states=len(palette),non_air=solid_count,air=len(data['blocks'])-solid_count)
print(json.dumps(dict(counts),indent=2))
print('SHA-256',sha256(p.read_bytes()).hexdigest())

