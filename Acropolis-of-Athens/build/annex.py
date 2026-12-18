"""Additional places from the Chinese list, alongside the old plan's markers."""
from land import *
from temples import cells,P1

def bedrock(w):
    # Continuous courses of the earlier temple under the classical terrace.
    r=Random(303)
    for x,z,u,v in cells(P1,-33,-12,33,15):
        if abs(u)>29 or v<-9 or v>11 or abs(u+10)<1.4:
            for y in range(37,43):
                w.set(x,y,z,r.choice([CROWN,ASH,'cut_sandstone','sandstone',GROUND]))
        elif abs(v-1.5)<.6:
            w.box(x,37,z,x,42,z,ASH)
    # A recessed interpretive display with a short stair, retaining walls,
    # and a viewing cut at the foot of the three-tier stylobate.
    for y,b in enumerate(('tuff','andesite','packed_mud',ASH,'mud_bricks',GROUND,'cut_sandstone',CROWN),36):
        w.box(190,y,233,216,y,247,b) if y<43 else None
    w.air(192,38,234,214,42,245)
    w.air(207,43,242,214,43,244)
    for x in range(191,216):
        edge=round(237-(x-199)*.32)
        for y in range(38,43):
            for z in range(233,edge+1 if y<40 else edge):
                w.set(x,y,z,r.choice([DRESSED,'smooth_sandstone','cut_sandstone',CROWN,GROUND,ASH]))
        for z in range(max(234,edge+1),246):
            w.set(x,37,z,PAVE if z!=244 else MAR)
        if x%4==0:
            w.set(x,42,244,LIGHT)
            w.set(x,38,edge+1,'quartz_pillar',axis='x')
            w.set(x+1,38,edge+1,'bone_block',axis='x')
            w.set(x,39,edge+1,'smooth_quartz_slab')
    w.box(191,38,233,215,42,233,ASH)
    for xx in (191,215):w.box(xx,38,233,xx,42,246,ASH)
    for j in range(6):
        x=214-j
        w.box(x,37,242,x,42-j,244,DRESSED)
        w.box(x,43-j,242,x,43-j,244,'smooth_sandstone_stairs',facing='east')
    for z in (241,245):
        w.box(207,44,z,214,44,z,'sandstone_wall',west='low',east='low')
    w.box(206,44,241,206,44,245,'sandstone_wall',north='low',south='low')
    sign(w,216,43,245,'[ 02B ]','古帕特农神庙','下行参观基址','剖面示意',facing='north')
    sign(w,196,37,244,'古帕特农神庙','旧基址与柱鼓','剖面示意',facing='north')
    w.cut('foundation trench',191,38,233,215,42,246)

def eleusinion(w):
    # Small excavation on the lower north slope, approached through an olive grove.
    r=Random(710)
    ribbon(w,[(17,143),(34,143),(47,144)],5,2,PAVE)
    ribbon(w,[(46,109),(46,136)],5,1,PAVE)
    for x in range(30,64):
        for z in range(128,155):
            if (x-46)**2+1.5*(z-141)**2>338:continue
            w.set(x,5,z,r.choice([SAND,GROUND,PAVE,ASH,'packed_mud','coarse_dirt']))
    for x0,z0,X,Z in [(31,129,31,138),(32,129,58,129),(62,134,62,152),(35,153,60,153),(37,134,56,134),(37,147,56,147),(56,134,56,147),(51,134,51,147),(37,134,37,139),(37,145,37,147),(37,139,42,139),(41,141,41,146)]:
        length=max(X-x0,Z-z0)
        for t in range(length+1):
            x=x0+t*(X>x0);z=z0+t*(Z>z0)
            w.set(x,5,z,DRESSED)
            if r.random()<.31 or z==143:continue
            h=r.choice([5,5,6,6,6,7])
            if h>5:w.box(x,6,z,x,h,z,r.choice([CROWN,'sandstone',ASH]))
            w.set(x,h+1,z,r.choice(['smooth_sandstone_slab','sandstone_slab']))
    for x in range(35,61,4):
        w.box(x,6,150,x+1,6,151,DRESSED)
        if x in (39,47,55):w.box(x,7,150,x,r.randint(7,9),150,'quartz_pillar')
    for z in (134,138,144,147):
        w.box(35,6,z,35,r.randint(6,8),z,'quartz_pillar')
    w.box(48,6,139,49,6,141,DRESSED)
    w.set(49,7,140,'chiseled_sandstone')
    for x,z in ((30,132),(60,131),(31,151),(60,155)):garden(w,x,5,z,1,6)
    sign(w,29,5,140,'[ 07B ]','厄琉希尼翁神庙','北麓遗址','Eleusinion',facing='west')

def cave(w,h):
    # Profile a rock-cut recess using the existing height map as the outer
    # boundary. A masonry core closes the cave on all but the east side.
    r=Random(111)
    for x in range(302,360):
        for z in range(191,212):
            d=abs(z-201)
            floor=15 if x<337 else max(5,15-(x-337))
            natural=int(h[z,x]);sky=max(natural,floor)
            cap=min(sky,30)
            if natural<floor and d>5: continue
            if cap>=6:
                w.box(x,6,z,x,cap,z,'andesite')
                for y in range(max(6,cap-4),cap+1):
                    w.set(x,y,z,r.choice(['tuff','stone','dripstone_block','cobblestone',U+'wore_stone']))
            if x<305:continue
            rad=1.28-((x-315)/12)**2 if x<315 else 1-(min(x,335)-315)*.027
            a=rad-(d/8.2)**2
            if (a<=0 and d>3) or (x>334 and d>3):continue
            roof=floor+round(4+8*sqrt(max(0,a))+cos(x*.86+z*.64))
            w.air(x,floor+1,z,x,max(roof,natural if x>=331 else floor+4),z)
            if x<=330:w.set(x,floor,z,r.choice(['tuff','packed_mud',ASH,'andesite','coarse_dirt']))
            elif d<=3:
                w.set(x,floor,z,'stone_brick_stairs' if 337<=x<=346 else PAVE,**({'facing':'west'} if 337<=x<=346 else {}))
                if d==3:w.set(x,floor+1,z,'stone_brick_wall',east='low',west='low')
    for x,z in ((308,202),(313,195),(318,207),(326,196),(331,205),(339,201),(345,201)):
        if x<=330:w.set(x,15,z,LIGHT)
        else:w.set(x,15-(x-337),z+3,LIGHT)
    w.box(309,16,199,311,16,202,CROWN)
    w.box(310,17,200,310,19,201,'chiseled_sandstone')
    w.set(310,20,200,'smooth_sandstone_slab')
    for x,z in ((311,197),(315,206),(322,197),(317,195)):
        w.set(x,16,z,DRESSED);w.set(x,17,z,'decorated_pot')
    sign(w,348,5,196,'[ 11B ]','阿格拉瑞翁','东坡岩洞','Aglauros',facing='east')
    sign(w,321,15,204,'阿格拉瑞翁','东坡洞窟圣所',facing='east')
    w.cut('cave',305,16,193,333,27,209)

def build(w,h):
    bedrock(w);eleusinion(w);cave(w,h)
