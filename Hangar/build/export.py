"""Assemble the winter hangar and write one Java Edition structure."""
from pathlib import Path
import sys, json
from collections import Counter
here=Path(__file__).resolve().parent
out=here/'work'
sys.path.insert(0,str(here.parents[1]/'Wolfsburg-Kanalwerk'/'work'/'lib'))
sys.path.insert(0,str(out))
import numpy as np
from engine import World, DIM
from walkthrough import WalkGraph
import floor,structure,east,west,roof,apron,winter
def save(name,data):
    (out/(name+'.json')).write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf8')
def main():
    w=World()
    floor.base(w)
    winter.build(w)
    structure.wall(w)
    structure.gable(w,32,-1)
    structure.gable(w,152,1)
    roof.build(w)
    east.build(w)
    west.build(w)
    apron.build(w)
    # Require visually and physically clear space over the circle and through the entrance.
    for x,y,z,X,Y,Z in ((62,5,40,102,20,208),(62,5,150,102,25,208)):
        occupied=np.unique(w.grid[y:Y+1,z:Z+1,x:X+1])
        assert all(w.palette[k][0] in ('minecraft:air','minecraft:light') for k in occupied),[w.palette[k][0] for k in occupied]
    assert not w.issues,w.issues
    assert all(w.get(*pos).endswith('_wall_sign') for pos in w.signs)
    data={','.join(map(str,k)):s[0] for k,s in w.signs.items()}
    targets={'主门':(82,4,152),'中央黄圈':(82,4,92),'西侧地沟':(60,4,85),'东侧地沟':(104,4,85),
        '北门内侧':(82,4,36),'西北疏散口':(57,4,30),'东北疏散口':(107,4,30),
        '后场装卸坪':(82,4,23),'西灯塔':(25,5,182),'东灯塔':(139,5,182),'防护墩':(127,4,176),
        **east.TARGETS,**west.TARGETS}
    start=[82,4,194]
    graph=WalkGraph(w.grid,w.palette)
    paths=graph.report(start,targets)
    blocked={k:v for k,v in paths['targets'].items() if not v['reachable']}
    print('routes',len(targets)-len(blocked),'of',len(targets),blocked,flush=True)
    np.save(out/'grid.npy',w.grid)
    for key,d in [('palette',w.palette),('signs',data),('clear',w.mask),('points',{'start':start,'targets':targets}),('routes',paths)]:
        save(key,d)
    counts=Counter()
    for i,n in enumerate(np.bincount(w.grid.ravel())):
        counts[w.palette[i][0]]+=int(n)
    save('materials',dict(counts.most_common()))
    assert not blocked,blocked
    report=w.export(here.parent/'hangar.nbt')
    report.update(walk_targets=len(targets),central_clear_span=[41,16,169],entrance=[41,21],highest_block_y=int(np.nonzero(w.grid)[0].max()))
    save('report',report)
    print(report)
if __name__=='__main__':main()
