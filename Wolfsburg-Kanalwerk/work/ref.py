import re,html,urllib.request as u
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from PIL import Image
def read(url):return u.urlopen(u.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=14).read()
def get(pair):
 i,p=pair
 if not re.search('VW|olkswagen|olfsburg|[kK]raftwerk|[Mm]ittelland',p):return
 for url in ['https://upload.wikimedia.org/wikipedia/commons/thumb/'+p+'/1280px-'+p.split('/')[-1],'https://upload.wikimedia.org/wikipedia/commons/'+p]:
  try:
   im=Image.open(BytesIO(read(url)))
   im.thumbnail((1350,900))
   im.convert('RGB').save('work/ref'+str(i)+'.jpg')
   print(i,p,flush=True);break
  except Exception as e:print(i,str(e),flush=True)
pages=['https://en.wikipedia.org/wiki/Wolfsburg_Volkswagen_Plant','https://de.wikipedia.org/wiki/Volkswagenwerk_Wolfsburg']
imgs=[]
for page in pages:
 try:
  d=read(page).decode()
  imgs+=re.findall('commons/thumb/([^/]+/[^/]+/[^/]+)/',d)
 except Exception as e:print(e)
with ThreadPoolExecutor(5) as ex:list(ex.map(get,enumerate(dict.fromkeys(imgs))))
