import urllib.request as req, json, pathlib, io, zipfile, hashlib,concurrent.futures
from pathlib import Path
dir_icons=Path('../../../icon-exports-x32')
def fetch(url):
 return req.urlopen(req.Request(url,headers={'User-Agent':'Wolfsburg-Kanalwerk/1.0'}),timeout=30).read()
def getmod(mod,version):
 f=next(v for v in version['files'] if v['primary'])
 print(f['url'],version['date_published'],flush=True)
 raw=fetch(f['url'])
 assert hashlib.sha512(raw).hexdigest()==f['hashes']['sha512']
 z=zipfile.ZipFile(io.BytesIO(raw))
 icons={p.stem.split('__')[1] for p in dir_icons.glob(mod+'__*.png')}
 states={}
 for fname in z.namelist():
  if fname.startswith('assets/'+mod+'/blockstates/') and fname.endswith('.json'):
   try:states[Path(fname).stem]=json.loads(z.read(fname))
   except Exception as e: print(fname,e)
 print(mod,len(states),'available icons',len(icons),'missing state',len(icons-states.keys()),'missing icon',len(states.keys()-icons),flush=True)
 print('no state',str(sorted(icons-states.keys()))[:400],flush=True)
 name=mod+'_'+version['version_number']
 Path(name+'.json').write_text(json.dumps(states,separators=(',',':')),encoding='utf-8')
 for n in 'iron_block_pipes iron_block_reinforced iron_block_smooth iron_block_sheets red_bricks raw_oak_drawer coffee_machine chair'.split():
  if n in states:print(n,str(states[n])[:350],flush=True)
def findy():
 h=json.loads(fetch('https://api.modrinth.com/v2/search?query=yuushya'))['hits']
 print([(it['slug'],it['title']) for it in h])
 for it in h:
  if 'Townscape' in it['title']:
   ver=json.loads(fetch('https://api.modrinth.com/v2/project/'+it['slug']+'/version?loaders=%5B%22neoforge%22%5D&game_versions=%5B%221.21.1%22%5D'))
   print([(v['version_number'],v['files'][0]['size']) for v in ver][:10])
   if ver: 
    Path('mod_yuushya.json').write_text(json.dumps(ver))
    getmod('yuushya',ver[0])
   break
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as t:
  jobs=[t.submit(getmod,'rechiseled',json.loads(Path('mod_rechiseled.json').read_text())[i]) for i in (0,1)]
  jobs.append(t.submit(findy))
  for j in jobs:
   try: j.result()
   except Exception as e: print(str(e))
