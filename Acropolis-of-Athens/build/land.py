
"""Acropolis escarpment, western ascent, pedestrian landscape. World north is -Z."""
import numpy as np
from random import Random
from math import sin,cos,pi,hypot,sqrt,radians
from PIL import Image,ImageDraw
from engine import DIM
R='rechiseled:';U='yuushya:'
PAVE=U+'smooth_sandtile'; GROUND=U+'sandstone_acrylic';PINK=U+'cream_worn_concrete'
DRESSED=U+'pale_bricks_0';ASH=U+'pale_bricks';CROWN=U+'pale_bricks_2'
WHITE=U+'marble'; SAND='smooth_sandstone';TRIM='smooth_quartz'
MAR=R+'quartz_block_tiles'; BRONZE='waxed_oxidized_cut_copper'
GOLD='waxed_cut_copper';LIGHT='ochre_froglight'
PALM=('azalea_leaves','oak_leaves','birch_leaves','spruce_leaves')
edges=[(55,199),(70,192),(67,188),(90,177),(108,168),(115,159),(139,156),(168,147),(178,152),(193,148),(213,144),(237,161),(259,159),(275,171),(300,171),(334,226),(302,233),(265,241),(229,250),(187,264),(155,258),(114,249),(86,243),(78,239),(69,239),(62,233),(61,220),(56,214)]
def garden(w,x,y,z,kind=0,height=8):
    """Umbrella pine, olive, cypress or flowering Judas tree."""
    rng=Random(x*159+z+y)
    stem='stripped_dark_oak_log' if kind!=1 else 'stripped_oak_log'
    def put(a,b,c,blk,**k):
        if 0<a<415 and 0<c<391 and w.grid[b,c,a]==0:w.set(a,b,c,blk,**k)
    h=height
    for i in range(1,1+h):put(x,y+i,z,stem,axis='y')
    if kind==2:
        for i in range(2,h+3):
            r=1.5 if i<.7*h else 1.18 if i<h else .62
            for u in (-1,0,1):
                for v in (-1,0,1):
                    if hypot(u,v)<=r:put(x+u,y+i,z+v,'spruce_leaves',persistent=True,distance=1)
        return
    for i in range(6):
        a=i*pi/3+rng.uniform(-.3,.3)
        r=(2.65 if kind==0 else 1.65)*rng.uniform(.7,1.3)
        n=x+round(r*cos(a));m=z+round(r*sin(a));b=y+h+rng.randint(-2,1)
        for t in range(4):
            put(round(x+(n-x)*t/3),round(y+h-4+(b-y-h+4)*t/3),round(z+(m-z)*t/3),stem,axis='z' if i%2 else 'x')
        for q in range(-2,3):
            for u in range(-3,4):
                for v in range(-3,4):
                    if u*u+v*v+q*q*(2.45 if kind==0 else 1.65)+rng.random()*2 <= (10 if kind==0 else 6.7):
                        b0=('oak_leaves','azalea_leaves','birch_leaves','flowering_azalea_leaves')[kind]
                        put(n+u,b+q,m+v,b0,persistent=True,distance=1)
def sign(w,x,y,z,*lines,facing='south',wood='dark_oak'):
    w.set(x,y+1,z,'polished_andesite')
    w.set(x,y+2,z,'dark_oak_planks')
    dx,dz={'north':(0,-1),'south':(0,1),'west':(-1,0),'east':(1,0)}[facing]
    w.sign(x+dx,y+2,z+dz,facing,lines,wood=wood)
    w.set(x,y+3,z,'polished_andesite_slab')
def lamp(w,x,y,z):
    w.set(x,y+1,z,'polished_blackstone')
    w.box(x,y+2,z,x,y+4,z,'nether_brick_fence')
    w.set(x,y+5,z,'lantern')
def ribbon(w,points,y,width,b):
    for (x,z),(X,Z) in zip(points,points[1:]):
        n=max(abs(X-x),abs(Z-z))
        for t in range(n+1):
            u,v=round(x+(X-x)*t/n),round(z+(Z-z)*t/n)
            w.box(u-width,y,v-width,u+width,y,v+width,b)
def sample(w,sel,names,rng,prob=None):
    vals=[w.block(t,{}) for t in names]
    return rng.choice(vals,size=sel.sum(),p=prob)
def landscape(w):
    # Closed, stepped rock skin with a second layer and reinforced outer rim.
    # Sparse below ground to keep this a usable single Minecraft structure.
    width,_,depth=DIM
    rng=np.random.default_rng(907)
    z,x=np.mgrid[:depth,:width]
    inside=Image.new('L',(width,depth))
    ImageDraw.Draw(inside).polygon(edges,fill=1)
    plateau=np.array(inside)>0
    dist=np.full(x.shape,1e9)
    for (x0,z0),(x1,z1) in zip(edges,edges[1:]+edges[:1]):
        dx=x1-x0;dz=z1-z0
        t=np.clip(((x-x0)*dx+(z-z0)*dz)/(dx*dx+dz*dz),0,1)
        dist=np.minimum(dist,np.hypot(x-x0-dx*t,z-z0-dz*t))
    wobble=(1.6*np.sin(x*.17+z*.13)+np.sin(z*.26-x*.29)+.85*np.sin(x*.53+z*.14)+rng.random(x.shape)*.7)
    d=np.maximum(.15,dist+wobble*.63)
    south=np.maximum(0,(z-222)/43.)
    elevation=np.interp(d,[0,1.8,5,8,11,15,20,25,32,38],[36,33,26,19,15,11,8,7,5,5])
    elevation=np.minimum(elevation,5+np.maximum(265-z,0)*2.1)
    elevation=np.minimum(elevation,5+np.maximum(z-114,0)*1.95)
    elevation+=np.minimum(np.maximum(0,elevation-6)/6,1)*(wobble*1.25+np.sin(.09*x+.19*z))
    h=np.where(plateau,43,np.clip(np.rint(elevation),5,36)).astype('i2')
    h[:115]=5;h[265:]=5
    # Grass base across the park. The base is continuous under indoor floors too.
    w.box(0,4,0,width-1,4,depth-1,'stone')
    w.box(0,5,0,width-1,5,depth-1,'grass_block')
    for xx in (0,width-1):w.box(xx,0,0,xx,3,depth-1,'stone')
    for zz in (0,depth-1):w.box(0,0,zz,width-1,3,zz,'stone')
    w.grid[5]=np.take([w.block(q,{}) for q in ('grass_block','moss_block','coarse_dirt','rooted_dirt')],rng.choice(4,h.shape,p=[.81,.11,.053,.027]))
    low=np.minimum.reduce([h,np.roll(h,1,1),np.roll(h,-1,1),np.roll(h,-1,0),np.roll(h,1,0)])-1
    rim=plateau&(dist<2.8)
    low[rim]=np.minimum(22,low[rim])
    # Each surface column overlaps its four neighbours, even at the sharp
    # drop behind the Asklepieion. Avoid open diagonals at the cliff toe.
    for dz,dx in ((1,1),(1,-1),(-1,1),(-1,-1)):
        low=np.minimum(low,np.roll(h,(dz,dx),(0,1))-1)
    rock=['tuff','stone','andesite',U+'wore_stone','dripstone_block','cobblestone',U+'terracotta_cobblestone',ASH]
    cliff=np.array([w.block(q,{}) for q in rock])
    wall=np.array([w.block(q,{}) for q in (ASH,U+'square_brick',U+'pale_bricks_3',GROUND,'mud_bricks',U+'terracotta_cobblestone')])
    for y in range(6,44):
        use=(h>=y)&(low<=y)
        if not use.any():continue
        zz,xx=np.nonzero(use)
        noise=np.cos(xx*.46+zz*.16+np.sin(y*.47))+.61*np.sin(xx*.15-zz*.52+y*.18)+np.sin(zz*.11+xx*.1+y*.22)
        p=np.clip(np.floor((noise+2.35)*1.52+rng.uniform(-.55,.55,len(xx))),0,7).astype(int)
        b=cliff[p]
        if y>=31:
            choice=((xx//5+zz//4)*11+y//2*3+np.floor(np.cos(zz/13)*3)).astype(int)
            wall_side=plateau[zz,xx] & (y>=32+2*np.sin(xx/9)+np.sin(zz/3))
            if y>=42:choice[:]=2
            wall_idx=choice%len(wall)
            wall_idx[(wall_idx>=4)&(np.sin(xx/9+zz/5)+np.sin(y*.97+xx/11)<.55)]=0
            b[wall_side]=wall[wall_idx[wall_side]]
        w.grid[y,zz,xx]=b
    for xx in range(58,335,15):
        for zz in range(145,266,16):
            if h[zz,xx]==43:
                w.box(xx,6,zz,xx,41,zz,'stone')
                w.set(xx,6,zz,LIGHT)
    # Limestone, sand and sparse vegetation on ledges.
    top=(h>=6)&(h<18)
    iz,ix=np.where(top)
    w.grid[h[iz,ix],iz,ix]=sample(w,top,['moss_block','grass_block','coarse_dirt',ASH,'andesite','tuff'],rng,[.23,.27,.15,.13,.11,.11])
    choice=[PAVE,'smooth_sandstone',U+'pale_bricks_2',U+'cream_worn_concrete','cut_sandstone','end_stone','white_terracotta']
    w.grid[43,plateau]=sample(w,plateau,choice,rng,[.49,.22,.12,.045,.08,.01,.035])
    # Deliberately low parapet with coping, including the north-wall fragments.
    border=plateau & (dist<1.17)
    w.grid[44,border]=sample(w,border,[DRESSED,CROWN,'smooth_sandstone','cut_sandstone'],rng)
    for a in range(98,145,4):
        v=int(np.flatnonzero(plateau[:,a])[0])
        for i in range(3):
            w.box(a+i,36,v,a+i,38,v,'quartz_pillar',axis='z')
    # Modern paved paths on the summit, with a second arc below the north rampart.
    for coords,sz in [
        ([(78,209),(102,204),(130,199),(153,200),(184,197),(219,187),(242,192),(259,202),(305,214)],2),
        ([(123,200),(145,214),(151,228),(157,235),(167,248),(186,255),(223,243),(245,227),(245,204),(235,188)],1),
        ([(135,199),(138,181),(144,170),(147,160),(157,157)],1),
        ([(218,187),(218,176),(236,171),(258,178)],1),
        ([(104,205),(103,219),(124,226),(142,223)],1)]:
        ribbon(w,coords,43,sz,'smooth_sandstone')
    # The perimeter promenade folds into the much narrower southern saddle.
    for p in ([(17,109),(402,109)],[(17,17),(17,380),(403,380),(403,340)],[(404,18),(404,264)],[(40,108),(40,49),(58,49)],[(353,49),(404,49)],[(360,109),(358,256),(401,257)],[(200,101),(200,110)]):
        ribbon(w,p,5,3,PAVE)
        ribbon(w,p,5,1,'smooth_sandstone')
    # City limits, links to both the small square and summit stair.
    w.box(55,5,5,354,5,104,PAVE)
    w.box(45,5,94,58,5,100,PAVE)
    w.box(350,5,94,359,5,100,PAVE)
    w.box(114,5,104,121,5,110,PAVE)
    w.box(289,5,104,296,5,110,PAVE)
    w.box(17,5,203,33,5,215,PAVE)
    w.box(15,5,256,103,5,261,PAVE)
    # Stone promenade outside the south theatres, with branches to all six
    # forecourts. The monuments are placed afterwards and keep their paving.
    for way,r in (
        ([(17,333),(60,333),(94,335),(148,335),(181,337),(222,336),(260,349),(277,350),(282,365),(310,374),(332,370),(353,348),(374,337),(404,343)],2),
        ([(53,380),(53,321)],2), ([(158,380),(158,325)],1),
        ([(17,259),(90,259),(95,269),(96,300),(101,308),(161,306),(196,307),(220,305),(232,311),(233,339)],1),
        ([(404,257),(404,343)],2), ([(366,338),(366,328)],1),
        ([(318,380),(318,368)],1), ([(260,349),(271,342)],1)):
        ribbon(w,way,5,r,PAVE)
        if r==2:ribbon(w,way,5,1,'smooth_sandstone')
    for x,z in [(43,337),(69,337),(110,331),(141,331),(168,333),(207,332),(238,346),(257,352),(371,344),(391,345),(91,283),(145,302),(229,321),(327,375)]:
        lamp(w,x,5,z)
    for x,z in ((75,338),(110,339),(141,339),(182,341),(205,340),(342,365),(387,344)):
        w.box(x-2,6,z,x+2,6,z,'spruce_stairs',facing='south')
    sign(w,25,5,329,'15  希罗德剧场','16–20  向东 →',facing='south')
    sign(w,237,5,330,'医神圣所 ↖','← 欧迈尼斯柱廊','东剧场 →',facing='south')
    # Northern substructure lighting is hidden inside the hollow terrain.
    for zz in range(142,262,10):
        for xx in range(60,337,11):
            if h[zz,xx]>=12:w.set(xx,5,zz,LIGHT)
    return h,plateau,dist
def planting(w,h,plateau,dist):
    rng=Random(601)
    occupied=[]
    for _ in range(2400):
        x,z=rng.randint(5,410),rng.randint(5,385)
        south=z>=266
        if south:
            if not ((93<x<167 and 270<z<303) or (25<x<273 and 341<z<374 and abs(x-52)>6 and abs(x-158)>5) or (349<x<396 and 340<z<374)):continue
        else:
            if x<357 and z<113 and x>50:continue
            if 304<=x<=357 and 191<=z<=211 or 28<=x<=64 and 126<=z<=155:continue
            if (abs(z-109)<6 or abs(x-17)<6 or abs(x-404)<6 or abs(x-358)<4 and z>103
                 or (x<110 and z>=251) or (x<91 and 192<z<242) or (x<70 and abs(z-49)<6) or
                 (z<101 and abs(x-40)<5) or (x>344 and abs(z-49)<6) or (z>249 and x>342)):continue
        y=int(h[z,x])
        if y>=19 or w.get(x,y,z) not in ('minecraft:grass_block','minecraft:coarse_dirt','minecraft:moss_block','minecraft:rooted_dirt'):continue
        if w.get(x,y+1,z)!='minecraft:air':continue
        if any((u-x)**2+(v-z)**2<32 for u,v in occupied):continue
        occupied.append((x,z))
        kind=rng.choices([0,1,2,3],[.31,.32,.32,.05])[0]
        garden(w,x,y,z,kind,rng.randint(8,15) if kind==2 else rng.randint(6,9) if kind==0 else rng.randint(4,6))
    for _ in range(14400):
        x,z=rng.randint(1,414),rng.randint(1,390)
        if (z<106 and 54<=x<=355) or (192<=z<=223 and x<90) or (z>265 and x>=228 and z<345) or (304<=x<=357 and 191<=z<=211):continue
        y=int(h[z,x])
        if y>=20 or w.get(x,y+1,z)!='minecraft:air':continue
        if w.get(x,y,z) not in ('minecraft:grass_block','minecraft:moss_block','minecraft:rooted_dirt'):continue
        w.set(x,y+1,z,rng.choices(['short_grass','fern','azalea','flowering_azalea','poppy','dandelion','cornflower','oxeye_daisy'],[35,14,9,6,3,4,1,2])[0])
    for x in range(25,401,21):
        for z in (105,384):
            if w.get(x,6,z)=='minecraft:air':lamp(w,x,5,z)
    for z in range(121,377,20):
        if abs(z-209)<9 or abs(z-259)<6:continue
        lamp(w,12,5,z)
        if z<258:lamp(w,409,5,z)
    for z in (110,181,238,372):
        sign(w,22,5,z,'ACROPOLIS','卫城山门 ↑' if z<200 else '南坡剧场 ↑',facing='west')
    sign(w,202,5,105,'卫城入口 →','西侧登山步道','← 南坡剧场',facing='north')
    sign(w,31,5,204,'PROPYLAIA','卫城山门',facing='west')
    sign(w,187,5,113,'卫城入口 →','← 剧场与圣所',facing='north')
def approach(w):
    # 38 risers with four landings. The paving is open through the entrance wall.
    w.air(18,6,204,28,10,213)
    w.box(17,5,204,28,5,213,PAVE)
    base=5
    for x in range(29,82):
        rise=x<75 and not( (x-29)%11 in (9,10) and x<70 )
        if base>=43:rise=False
        if rise:base+=1
        w.air(x,base+1,201,x,64,217)
        w.box(x,5,200,x,base-1 if base>5 else 5,218,ASH)
        w.box(x,base,201,x,base,217,'smooth_sandstone_stairs' if rise else 'smooth_sandstone',**({'facing':'east'} if rise else {}))
        for z in (200,218):
            w.box(x,base,z,x,base+1,z,CROWN)
            w.set(x,base+2,z,'smooth_sandstone_slab')
            if x%11==5:w.set(x,base+2,z,'lantern')
        for z in (205,213):
            if x<70 and x%11 not in (5,6):
                w.set(x,base+1,z,'polished_andesite_slab')
        if x%11==5:
            for z in (201,217):w.set(x,base,z,LIGHT)
    assert base==43
    # Agrippa pedestal rises beside the stairs.
    w.box(59,10,188,68,42,198,ASH)
    for y,r,b in ((43,4,DRESSED),(44,3,SAND),(45,3,CROWN),(46,2,'andesite'),(55,3,CROWN),(56,3,TRIM)):
        w.box(64-r,y,193-r,64+r,54 if y==46 else y,193+r,b)
    # Lower entry gate at the foot of the western flight.
    for z in (195,214):
        w.box(23,6,z,30,11,z+8,ASH)
        w.box(23,12,z,30,12,z+8,CROWN)
        w.box(22,7,z+1,22,11,z+7,'stone_bricks')
    w.box(24,12,204,27,13,213,DRESSED)
    for z in (203,214):
        w.box(23,6,z,27,11,z,'chiseled_sandstone')
        w.set(23,11,z,LIGHT)
    w.box(23,14,203,28,14,209,'smooth_sandstone_slab')
    w.box(26,14,210,27,14,216,'cut_sandstone_slab')
    w.box(24,11,206,27,11,211,'quartz_slab',type='top')
    w.cut('west stairs',23,6,202,80,48,217)


