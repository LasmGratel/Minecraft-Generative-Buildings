"""Stream the Java structure NBT and compare every entry with the design grid."""
from __future__ import annotations
from pathlib import Path
from collections import Counter
from hashlib import sha256
import gzip, json, struct, sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'Wolfsburg-Kanalwerk'/'work'/'lib'))
import numpy as np
import nbtlib
FILE=HERE.parent/'dry_hangar.nbt'
ROOT=HERE/'work'
EXPECTED=(224,72,224)
data=nbtlib.load(FILE,gzipped=True)
assert tuple(map(int,data['size']))==EXPECTED
assert int(data['DataVersion'])==3955
assert len(data['entities'])==0
palette=[(str(i['Name']),tuple(sorted((str(k),str(v)) for k,v in i.get('Properties',{}).items()))) for i in data['palette']]
design=json.loads((ROOT/'palette.json').read_text(encoding='utf8'))
lookup={(n,tuple(map(tuple,k))):i for i,(n,k) in enumerate(design)}
assert all(k in lookup for k in palette)
back=np.asarray([lookup[k] for k in palette],dtype=np.uint16)
matches=np.zeros((EXPECTED[1],EXPECTED[2],EXPECTED[0]),dtype=np.uint16)
seen=np.zeros(matches.shape,dtype=np.bool_)
signs=json.loads((ROOT/'signs.json').read_text(encoding='utf8'))
counts=Counter()
for block in data['blocks']:
    x,y,z=map(int,block['pos'])
    assert 0<=x<EXPECTED[0] and 0<=y<EXPECTED[1] and 0<=z<EXPECTED[2],(x,y,z)
    assert not seen[y,z,x],f'duplicate {(x,y,z)}'
    seen[y,z,x]=True
    state=int(block['state'])
    assert 0<=state<len(palette)
    matches[y,z,x]=back[state]
    if 'nbt' in block:
        assert palette[state][0].endswith('_wall_sign')
        tile=block['nbt']
        assert str(tile['id'])=='minecraft:sign'
        key=f'{x},{y},{z}'
        assert key in signs,('unexpected sign',key)
        for side in ('front_text','back_text'):
            assert len(tile[side]['messages'])==4
            messages=[json.loads(str(m)).get('text','') for m in tile[side]['messages']]
            if side=='front_text':assert messages==signs[key],(key,messages,signs[key])
        counts['signs']+=1
assert np.array_equal(matches,np.load(ROOT/'grid.npy',allow_pickle=False))
assert counts['signs']==len(signs),(counts['signs'],len(signs))
masks=json.loads((ROOT/'clear.json').read_text(encoding='utf8'))
allowed=np.zeros(matches.shape,dtype=np.bool_)
for x,y,z,X,Y,Z in masks.values():allowed[y:Y+1,z:Z+1,x:X+1]=True
expected_keep=(matches!=0)|allowed
assert np.array_equal(seen,expected_keep),'NBT placement set differs from non-air blocks and declared clearing masks'
counts.update(entries=len(data['blocks']),non_air=int(np.count_nonzero(matches)),explicit_air=int(np.count_nonzero(seen&(matches==0))),
              palette=len(palette),extra_air=int(np.count_nonzero(seen&~allowed&(matches==0))),sign_definitions=len(signs))
counts['sha256']=sha256(FILE.read_bytes()).hexdigest()
report=dict(counts)
(ROOT/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(report,ensure_ascii=False,indent=2))
