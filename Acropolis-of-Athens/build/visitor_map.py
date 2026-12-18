"""Draw an overhead visitor map from the finished voxel grid."""
from pathlib import Path
import json,sys
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'Wolfsburg-Kanalwerk'/'work'/'lib'))
import numpy as np
ROOT=HERE/'work'
g=np.load(ROOT/'grid.npy',mmap_mode='r',allow_pickle=False)
p=json.loads((ROOT/'palette.json').read_text(encoding='utf8'))
pts=json.loads((ROOT/'points.json').read_text(encoding='utf8'))
rgb=json.loads((HERE.parents[1]/'Wolfsburg-Kanalwerk'/'work'/'materials'/'icon_rgb.json').read_text(encoding='utf8'))
names=[q[0] for q in p]
F='C:/Windows/Fonts/msyh.ttc'
def ft(n):return ImageFont.truetype(F,n)
S=3;X0,Y0=42,180;W,H=1780,1460
im=Image.new('RGB',(W,H),(242,238,227));d=ImageDraw.Draw(im)
d.text((48,30),'雅典卫城 · 从雅典娜高地到普拉卡街巷',font=ft(39),fill=(44,53,53))
d.text((52,88),'现代雅典遗址与城市街区步行图  ·  北向上  ·  01—21 对应遗址编号',font=ft(21),fill=(104,104,95))
d.line((46,142,W-46,142),fill=(194,180,154),width=2)
surface=np.zeros((392,416,3),dtype=np.uint8);height=np.full((392,416),-1,dtype=np.int16)
for y in range(g.shape[0]):
    z,x=np.nonzero(g[y])
    if len(x):
        ids=g[y,z,x]
        surface[z,x]=np.asarray([rgb.get(names[int(i)],{}).get('top',(125,122,112)) for i in ids],dtype=np.uint8)
        height[z,x]=y
shade=np.where(height>=43,.98,np.where(height>=18,.92,np.where(height>=8,1.02,1.0)))
surface=(surface.astype(np.float32)*shade[:,:,None]).clip(0,255).astype(np.uint8)
im.paste(Image.fromarray(surface).resize((416*S,392*S),Image.Resampling.NEAREST),(X0,Y0))
d=ImageDraw.Draw(im);d.rectangle((X0-2,Y0-2,X0+416*S+1,Y0+392*S+1),outline=(125,124,114),width=3)
d.rounded_rectangle((X0+20,Y0+18,X0+92,Y0+115),radius=16,fill=(247,244,235),outline=(190,181,160),width=2)
d.text((X0+41,Y0+24),'N',font=ft(22),fill=(48,58,58))
d.polygon([(X0+56,Y0+53),(X0+41,Y0+87),(X0+56,Y0+78),(X0+71,Y0+87)],fill=(45,63,65))
nameset={'1':'帕特农神庙','2':'雅典娜古庙遗址','3':'厄瑞克忒翁神庙','4':'雅典娜普罗马科斯像','5':'山门','6':'雅典娜胜利神庙','7':'厄琉希尼翁','8':'布劳罗尼翁圣所','9':'青铜室','10':'潘朵席翁圣所','11':'阿格拉瑞翁','12':'雅典娜祭坛','13':'宙斯波利厄斯圣殿','14':'潘狄翁之殿','15':'希罗德·阿提库斯剧场','16':'欧迈尼斯柱廊','17':'阿斯克勒庇俄斯圣所','18':'狄俄倪索斯剧场','19':'雅典剧场遗址','20':'狄俄倪索斯圣所','21':'迈锡尼喷泉'}
for key in [str(i) for i in range(1,22)]:
    x,_,z=pts[key];cx=X0+x*S+1;cy=Y0+z*S+1;r=15
    d.ellipse((cx-r-2,cy-r-2,cx+r+2,cy+r+2),fill=(248,244,227))
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(41,63,66),outline=(245,242,231),width=2)
    bb=d.textbbox((0,0),key,font=ft(15));d.text((cx-(bb[2]-bb[0])/2,cy-(bb[3]-bb[1])/2-2),key,font=ft(15),fill=(255,252,242))
for key in ('02B','07B','11B'):
    x,_,z=pts[key];cx=X0+x*S+1;cy=Y0+z*S+1
    d.rounded_rectangle((cx-23,cy-14,cx+23,cy+14),radius=6,fill=(157,98,45),outline=(255,248,226),width=3)
    bb=d.textbbox((0,0),key,font=ft(13));d.text((cx-(bb[2]-bb[0])/2,cy-(bb[3]-bb[1])/2-2),key,font=ft(13),fill='white')
L,R=1320,1738
d.rounded_rectangle((L,175,R,1348),radius=22,fill=(250,248,240),outline=(213,204,185),width=2)
d.text((L+23,197),'遗址与街区索引',font=ft(26),fill=(47,62,62))
d.text((L+25,238),'卫城平台及西侧登山道',font=ft(17),fill=(136,108,73));y=273
for no in list(range(1,15))+[21]:
    d.ellipse((L+26,y+2,L+54,y+30),fill=(41,63,66));bb=d.textbbox((0,0),str(no),font=ft(13))
    d.text((L+40-(bb[2]-bb[0])/2,y+6),str(no),font=ft(13),fill='white')
    d.text((L+68,y+1),nameset[str(no)],font=ft(17),fill=(53,57,53));y+=34
d.line((L+22,y+2,R-22,y+2),fill=(217,208,187),width=2);y+=17
d.text((L+25,y),'南坡剧场与柱廊',font=ft(17),fill=(136,108,73));y+=32
for no in range(15,21):
    d.ellipse((L+26,y+2,L+54,y+30),fill=(41,63,66));bb=d.textbbox((0,0),str(no),font=ft(13))
    d.text((L+40-(bb[2]-bb[0])/2,y+6),str(no),font=ft(13),fill='white')
    d.text((L+68,y+1),nameset[str(no)],font=ft(16),fill=(53,57,53));y+=32
d.line((L+22,y+4,R-22,y+4),fill=(217,208,187),width=2);y+=18
d.text((L+25,y),'附加探访点',font=ft(17),fill=(136,108,73));y+=31
for code,title in [('02B','古帕特农神庙基址剖面'),('07B','厄琉希尼翁北麓遗址'),('11B','阿格劳里翁东坡岩洞')]:
    d.rounded_rectangle((L+26,y+2,L+76,y+27),radius=6,fill=(157,98,45))
    bb=d.textbbox((0,0),code,font=ft(12));d.text((L+51-(bb[2]-bb[0])/2,y+6),code,font=ft(12),fill='white')
    d.text((L+88,y+2),title,font=ft(15),fill=(53,57,53));y+=31
d.line((L+22,y+8,R-22,y+8),fill=(217,208,187),width=2);y+=24
d.text((L+25,y),'普拉卡与蒙纳斯提拉奇',font=ft(17),fill=(136,108,73));y+=31
for line in ('25 栋店屋与露台公寓','圣光堂、雅典娜展馆、拱廊市集','广场喷泉、街边咖啡与集市摊位'):
    d.text((L+28,y),line,font=ft(15),fill=(63,67,60));y+=25
d.text((48,1370),'比例为游戏内步行尺度的创作性重建  ·  遗迹位置依用户提供的平面图编排',font=ft(17),fill=(105,101,91))
out=HERE.parent/'acropolis_visitor_map.png';im.save(out);print(out)