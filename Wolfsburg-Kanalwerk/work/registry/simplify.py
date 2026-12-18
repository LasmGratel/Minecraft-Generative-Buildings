import json
from pathlib import Path
from collections import Counter
def simplify(state):
 d={}
 def condition(t):
  for prop,values in t.items():
   if prop in ('OR','AND'):
    for sub in values: condition(sub)
   else: d.setdefault(prop,set()).update(str(values).split('|'))
 for key in state.get('variants',{}):
  if key: condition(dict(q.split('=',1) for q in key.split(',')))
 for part in state.get('multipart',[]): condition(part.get('when',{}))
 return {k:sorted(v) for k,v in d.items()}
for mod,version in [('rechiseled','1.3.0-neoforge-mc1.21'),('yuushya','2.3.0')]:
 d=json.loads(Path(mod+'_'+version+'.json').read_text())
 print(mod,len(d),Counter(tuple(sorted(v.keys())) for v in d.values()))
 simplified={key:simplify(v) for key,v in d.items()}
 print('properties',Counter(tuple(sorted(v)) for v in simplified.values()).most_common(18))
 Path(mod+'.json').write_text(json.dumps(simplified,ensure_ascii=False,separators=(',',':')),encoding='utf8')
 if mod=='yuushya':
  for k in 'chair_blue_concrete couch_blue_wool office_chair_black_wool bar_stool_raw_oak_wood raw_oak_table oak_table bench_raw_oak_wood inner_bed_0 laptop monitor_with_keyboard_and_mouse steel_structure air_conditioning_condenser'.split():print(k,simplified[k])
