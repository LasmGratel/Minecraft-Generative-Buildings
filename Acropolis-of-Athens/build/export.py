
"""Build Athens and export a single Java Edition structure."""
from pathlib import Path
import sys,json,time
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'Wolfsburg-Kanalwerk'/'work'/'lib'))
sys.path.insert(0,str(here/'work'))
import numpy as np
from engine import World
import land,summit,south_slope,temples,monastiraki,plaka,annex
from walkthrough import WalkGraph
work=here/'work'
def targets():
    return summit.MARKS|{
        '1':[159,43,229],'3':[192,43,168],
        '02B':[200,37,243],'07B':[45,5,141],'11B':[316,15,201],
        '15':[32,5,331],'16':[151,5,332],'17':[198,5,307],'18':[265,5,347],'19':[366,5,337],'20':[318,5,369],
        'Parthenon west':[166,46,233],'Cella':[199,46,222],'East portico':[229,46,212],'South gap':[204,46,234],
        'Erechtheion north':[164,44,162],'Inner gallery':[179,46,166],'Korai':[172,45,177],
        'Korai plaque':[179,43,179],'Greek flag':[309,43,218],'Well':[153,31,161],'Nike inner':[69,45,231],
        'South seating':[53,10,290],'Herodeion floor':[53,5,310],'Dionysus floor':[301,5,325],
        'Stoa walk':[142,5,320],'Asklepieion interior':[215,5,298],'Odeon':[363,5,293],'Sanctuary':[322,5,357],
        'Church narthex':[83,5,41],'Church nave':[83,5,28],'Church altar':[93,5,28],
        'Cafe':[111,5,41],'Apartment':[108,11,37],'Wine shop':[133,5,88],'Wine upper':[129,17,84],
        'Record shop':[278,5,41],'Florist':[278,5,21],'Flower garden':[274,17,17],'Dining':[280,5,60],
        'Fountain':[300,5,89],'Pergola':[114,5,85],'Plaza':[205,5,24],'Cast':[231,5,65],'Market':[173,5,71],
        'Western stairs':[28,5,209],'Through the gate':[88,43,208],'North trail':[150,5,109]}
def main():
    t=time.time()
    w=World()
    h,pl,d=land.landscape(w)
    summit.build(w);temples.build(w)
    south_slope.build(w);plaka.build(w);monastiraki.build(w)
    annex.build(w,h)
    land.planting(w,h,pl,d)
    refine(w)
    if w.issues:
        print(w.issues);raise SystemExit(1)
    np.save(work/'grid.npy',w.grid)
    (work/'clear.json').write_text(json.dumps(w.mask),encoding='utf8')
    (work/'palette.json').write_text(json.dumps(w.palette),encoding='utf8')
    (work/'signs.json').write_text(json.dumps({','.join(map(str,k)):v[0] for k,v in w.signs.items() if w.get(*k).endswith('_wall_sign')},ensure_ascii=False,indent=2),encoding='utf8')
    goals=targets()
    (work/'points.json').write_text(json.dumps(goals,indent=2),encoding='utf8')
    print('built',round(time.time()-t,2),'seconds',np.count_nonzero(w.grid),'non-air',flush=True)
    if '--test' in sys.argv:
        g=WalkGraph(w.grid,w.palette)
        rep=g.report([205,5,24],goals)
        (work/'routes.json').write_text(json.dumps(rep,indent=2),encoding='utf8')
        for k,r in rep['targets'].items():
            if not r['reachable']:print(k,r)
        print('walk',sum(r['reachable'] for r in rep['targets'].values()),len(goals),flush=True)
        if not all(r['reachable'] for r in rep['targets'].values()): raise SystemExit(1)
    if '--write' in sys.argv:
        report=w.export(here.parent/'acropolis_of_athens.nbt')
        (work/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
        print(report,flush=True)
def refine(w):
    w.air(178,44,179,180,45,179)
    w.box(178,43,179,180,43,179,'smooth_sandstone')
    w.air(18,6,205,28,9,212)
if __name__=='__main__':main()

