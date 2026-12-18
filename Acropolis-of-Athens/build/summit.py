
"""Western gateway, votive precincts, terraces and flagged belvedere."""
from land import *
from math import floor
MARKS={}
def marker(w,index,x,z,name,sub='',third='',face='south'):
    sign(w,x,43,z,'[ %02d ]'%index,name,sub,third,facing=face)
    dx,dz={'north':(0,-1),'south':(0,1),'west':(-1,0),'east':(1,0)}[face]
    MARKS[str(index)]=[x+2*dx,43,z+2*dz]
def pill(w,x,z,y,h,side=1,ionic=False):
    if side==2:
        w.box(x,y,z,x+1,y,z+1,DRESSED)
        w.box(x,y+1,z,x+1,y+h-2,z+1,'quartz_pillar')
        for q in range(y+2,y+h-2,4):w.box(x,q,z,x+1,q,z+1,'bone_block',axis='y')
        w.box(x,y+h-1,z,x+1,y+h-1,z+1,CROWN)
        for t in (0,1):
            for d,f in ((-1,'east'),(2,'west')):
                w.set(x+d,y+h,z+t,'smooth_quartz_stairs',half='top',facing=f)
                w.set(x+t,y+h,z+d,'smooth_quartz_stairs',half='top',facing='south' if d==-1 else 'north')
        w.box(x,y+h,z,x+1,y+h,z+1,TRIM)
    else:
        w.set(x,y,z,DRESSED)
        w.box(x,y+1,z,x,y+h-1,z,'quartz_pillar',axis='y')
        w.set(x,y+h,z,'chiseled_quartz_block')
        for d in (-1,1):
            if ionic:
                w.set(x,y+h,z+d,'chiseled_quartz_block')
            else:w.set(x,y+h,z+d,'quartz_slab',type='top')
def gateway(w):
    # Projecting north and south wings flank the six-column gate.
    w.box(74,43,193,101,43,221,MAR)
    for z in (194,198,202,214,218,222):
        for x in (78,98):
            pill(w,x,z,44,10,2)
    for x in (78,98):
        w.box(x-1,55,193,x+2,55,224,DRESSED)
        w.box(x-1,56,193,x+2,56,224,'cut_sandstone')
        for z in range(193,225,2):
            w.box(x-1,56,z,x+2,56,z,'quartz_pillar')
        w.box(x-1,57,193,x+2,57,224,TRIM)
        for z in range(193,224):
            if x==78 and z in range(204,214):continue
            hh=min(3,(min(z-193,223-z))//4)
            if hh>0:w.box(x,58,z,x+1,57+hh,z,CROWN)
            w.box(x,58+hh,z,x+1,58+hh,z,'smooth_quartz_slab')
    # Pierced inner cross wall, separate pedestrian portals and three Ionic pairs.
    w.box(92,44,193,93,54,224,DRESSED)
    for mid,width,high in ((196,1,6),(201,1,6),(208,3,9),(215,1,6),(220,1,6)):
        w.air(92,44,mid-width,93,43+high,mid+width)
        w.box(91,44+high,mid-width-1,94,44+high,mid+width+1,TRIM)
        w.set(92,44+high,mid,LIGHT)
    for x in (82,86,90):
        for z in (204,212):pill(w,x,z,44,10,ionic=True)
    for z in (193,224):
        w.box(79,44,z,97,53,z,DRESSED)
        w.box(79,54,z,97,55,z,CROWN)
        for xx in (81,85,90,94):w.box(xx,47,z,xx+1,49,z,'smooth_sandstone')
    for z in (194,199,204,212,217,222):w.box(79,55,z,97,55,z+1,'smooth_quartz')
    for z,Z in ((194,204),(212,222)):
        w.box(79,56,z,91,56,Z,CROWN)
        for zz in range(z,Z,2):w.box(79,55,zz,91,55,zz,TRIM)
        for x in (83,88):
            for zz in (z+2,z+7):w.set(x,55,zz,LIGHT)
    w.box(75,43,188,98,43,193,MAR)
    w.box(82,43,182,98,43,190,MAR)
    for zz in (183,192):
        for x in (83,87,91,95):
            pill(w,x,zz,44,6)
        w.box(82,51,zz,96,51,zz,CROWN)
        w.box(82,52,zz,96,52,zz,'quartz_slab')
    w.box(81,44,184,81,49,192,DRESSED)
    w.box(97,44,182,97,50,192,DRESSED)
    w.box(83,44,182,96,50,182,DRESSED)
    w.box(83,47,182,84,48,182,'air')
    w.box(91,46,182,93,48,182,'air')
    for x in (84,89,94):
        w.box(x,50,183,x,50,192,WHITE)
        w.set(x,50,188,LIGHT)
    w.box(86,45,181,97,45,181,ASH)
    for i in range(5):w.box(81+i,44,184-i,85+i,45,184-i,DRESSED)
    for x in (82,87,92):
        pill(w,x,227,44,6)
    w.box(81,51,227,93,51,227,CROWN)
    w.box(81,52,227,93,52,227,'smooth_quartz_slab')
    for z in (225,226):w.box(84,46,z,92,48,z,CROWN)
    w.box(84,44,225,92,45,226,DRESSED)
    # Striping in the stone floor towards the east terrace.
    for z in (205,211):
        w.box(76,43,z,104,43,z,DRESSED)
        for x in range(78,105,4):w.set(x,43,z,LIGHT)
    marker(w,5,103,212,'卫城山门','Propylaia',face='north')
    # Small amphiprostyle Athena Nike shrine over its projecting block bastion.
    x,z=69,231
    for yy in range(13,44):
        w.box(61,yy,224,77,yy,238,ASH if yy%4 else GROUND)
        if yy>30:
            w.box(60,yy,226,60,yy,236,CROWN if yy%3==0 else GROUND)
            w.box(62,yy,239,77,yy,239,CROWN if yy%3==0 else GROUND)
    w.box(61,43,223,80,43,239,SAND)
    w.box(62,44,225,76,44,237,DRESSED)
    w.box(63,45,226,75,45,236,MAR)
    for xx in (64,74):
        for zz in (227,230,233,236):pill(w,xx,zz,46,5,ionic=True)
    for zz in (227,236):w.box(66,46,zz,72,51,zz,DRESSED)
    w.box(66,46,228,66,51,235,WHITE)
    w.box(72,46,228,72,51,235,WHITE)
    w.air(72,46,230,72,49,233)
    w.set(67,50,230,LIGHT)
    w.set(67,50,233,LIGHT)
    for xx in (63,75):
        w.box(xx,52,226,xx,52,237,DRESSED)
        for zz in range(226,238,2):w.set(xx,52,zz,'chiseled_quartz_block')
    w.box(64,52,226,74,52,237,CROWN)
    w.box(63,53,226,75,53,237,TRIM)
    for zz in range(226,238):
        inc=(min(zz-226,237-zz)+1)//3
        if inc:w.box(64,54,zz,74,53+inc,zz,DRESSED)
        w.box(63,54+inc,zz,75,54+inc,zz,'smooth_quartz_slab')
    for xx in (75,76):w.box(xx,45 if xx==75 else 44,230,xx,45 if xx==75 else 44,233,'smooth_quartz_stairs',facing='west')
    marker(w,6,79,235,'雅典娜胜利神庙','Athena Nike',face='north')
def ruin(w,cx,cz,a,b,deg,seed,parts=(),gaps=(),steps=2):
    """Fragmented, oriented excavation walls. Additional walls in local coordinates."""
    rng=Random(seed)
    ca=cos(radians(deg));sa=sin(radians(deg))
    def xy(i,j):
        return round(cx+i*ca-j*sa),round(cz+i*sa+j*ca)
    for dx in range(-a-b,a+b+1):
        for dz in range(-a-b,a+b+1):
            u,v=dx*ca+dz*sa,-dx*sa+dz*ca
            if abs(u)<=a+.6 and abs(v)<=b+.6:
                w.set(cx+dx,43,cz+dz,rng.choice([GROUND,GROUND,ASH,'packed_mud','coarse_dirt',PINK,GROUND]))
    wall=[(-a,-b,a,-b),(a,-b,a,b),(a,b,-a,b),(-a,b,-a,-b)]+list(parts)
    for idx,(i,j,I,J) in enumerate(wall):
        n=max(abs(I-i),abs(J-j))
        level=0
        for t in range(n+1):
            if t%3==0:level=rng.randint(0,steps)
            u=i+(I-i)*t/max(1,n);v=j+(J-j)*t/max(1,n)
            xx,zz=xy(u,v)
            w.set(xx,43,zz,CROWN)
            if any(idx==side and lo<=t<=hi for side,lo,hi in gaps):continue
            ht=max(0,level-rng.choice([0,0,0,1]))
            if ht:
                for q in range(ht):
                    w.set(xx,44+q,zz,rng.choice([CROWN,DRESSED,'sandstone','cut_sandstone',PINK,'smooth_sandstone']))
            if not ht or rng.random()<.25:
                w.set(xx,44+ht,zz,rng.choice(['sandstone_slab','smooth_sandstone_slab','smooth_quartz_slab']))
    for i in range(a*b//5):
        xx,zz=xy(rng.randint(-a+1,a-1),rng.randint(-b+1,b-1))
        if w.get(xx,44,zz)=='minecraft:air':w.set(xx,44,zz,rng.choice(['smooth_sandstone_slab','andesite_slab','cut_sandstone_slab']))
    return xy
def smaller(w):
    # Foundation masonry between the two standing temples.
    f=ruin(w,170,188,16,6,-17,2,parts=((-8,-6,-8,6),(5,-6,5,6),(-1,-6,-1,6),(-14,0,-8,0),(5,0,14,0)),gaps=((2,3,7),(1,4,8)))
    for u in (-14,-10,-6,-2,2,6,10,14):
        for v in (-5,5):
            x,z=f(u,v)
            if z>=181:w.set(x,44,z,'quartz_slab')
    marker(w,2,174,197,'雅典娜古庙','旧庙地基','古帕特农见02B',face='east')
    # The lost bronze is represented by its empty stepped pedestal here.
    w.box(123,43,193,131,43,201,DRESSED)
    w.box(124,44,194,130,44,200,CROWN)
    w.box(125,45,195,129,45,199,'smooth_sandstone')
    w.box(126,46,196,128,46,198,'cut_sandstone_slab')
    w.set(126,46,196,BRONZE);w.set(128,46,197,BRONZE)
    marker(w,4,124,202,'普罗马科斯像','基座示意','铜像见山下展馆')
    # The small precinct below the Nike bastion is indicated at the plan marker.
    ruin(w,89,237,6,3,10,7,parts=((-2,-3,-2,2),),gaps=((0,4,8),),steps=1)
    w.box(87,44,237,89,44,237,'chiseled_sandstone')
    marker(w,7,92,232,'厄琉希尼翁','图示位置','另见北麓 07B',face='north')
    # Brauronian courtyard and the parallel storehouse footings.
    f=ruin(w,109,231,11,7,11,8,parts=((-11,3,11,3),(7,-6,7,6),(-7,1,-7,7)),gaps=((0,4,8),),steps=2)
    for i in range(-9,9,3):
        x,z=f(i,3);w.set(x,44,z,'chiseled_sandstone');w.set(x,45,z,'smooth_quartz_slab')
    marker(w,8,108,221,'布劳罗尼翁圣所','Artemis',face='north')
    f=ruin(w,139,243,16,5,12,9,parts=((-16,1,16,1),(3,-5,3,5)),gaps=((0,13,16),),steps=1)
    for i in range(-14,16,4):
        x,z=f(i,-2);w.set(x,44,z,'chiseled_sandstone')
        if i%3==0:w.set(x,45,z,'quartz_pillar',axis='x')
    marker(w,9,136,234,'青铜室','Chalkotheke',face='north')
    # Olive tree and covered low precinct at the west of the Erechtheion.
    ruin(w,151,172,6,4,-18,10,parts=((-4,-3,4,-3),),gaps=((2,3,9),),steps=1)
    w.box(149,43,170,153,43,174,'moss_block')
    w.air(149,44,170,153,46,174)
    garden(w,151,43,172,1,7)
    w.set(149,44,171,'flowering_azalea')
    marker(w,10,145,176,'潘朵席翁圣所','圣橄榄树',face='west')
    # Arrephorion and the narrow shaft to the spring.
    ruin(w,133,165,5,4,-14,11,parts=((0,-4,0,4),),gaps=((2,2,5),),steps=1)
    w.box(130,43,164,132,43,166,TRIM)
    w.box(135,43,164,136,43,166,'smooth_stone')
    marker(w,11,130,171,'少女祭司居所','Arrephorion','东坡岩洞见11B')
    # Stone altar, eastern temenos and the diagonal Pandion precinct.
    ruin(w,205,176,3,5,-12,12,steps=1)
    w.box(204,44,173,206,44,179,'smooth_sandstone')
    w.box(205,45,174,206,45,178,'smooth_sandstone_slab')
    marker(w,12,201,181,'雅典娜祭坛','Altar of Athena',face='west')
    ruin(w,241,185,10,6,0,13,parts=((7,-5,7,5),(-1,-6,-1,-1)),gaps=((2,8,11),))
    ruin(w,257,174,7,5,0,23,parts=((-1,-5,-1,5),),steps=1)
    w.box(251,43,179,262,43,184,GROUND)
    for i in range(5):
        w.set(232+i*4,44,181,'sandstone')
        if i%2:w.set(232+i*4,45,181,'quartz_pillar',axis='y')
    marker(w,13,243,193,'宙斯波利厄斯','圣殿遗迹','Zeus Polieus')
    f=ruin(w,298,210,16,6,23,14,parts=((-2,-6,-2,6),(-4,-6,-4,6),(6,2,16,2)),gaps=((2,3,7),),steps=2)
    for i in range(-13,15,4):
        xx,zz=f(i,4);w.set(xx,44,zz,'chiseled_sandstone')
    marker(w,14,291,218,'潘狄翁之殿','Pandion')
    # Modern belvedere with a nine-stripe Greek flag.
    for dx in range(-9,10):
        for dz in range(-9,10):
            if hypot(dx,dz)<=8.7:
                w.set(311+dx,43,217+dz,MAR)
                if hypot(dx,dz)>8 and dx>0:w.set(311+dx,44,217+dz,'smooth_quartz_slab')
    w.box(312,44,217,314,45,219,DRESSED)
    w.box(313,46,218,313,62,218,'iron_bars')
    w.set(313,63,218,'gold_block')
    for u in range(15):
        for v in range(9):
            b='white_concrete' if (u<5 and v<5 and (u==2 or v==2)) or ((u>=5 or v>=5) and v%2==1) else 'blue_concrete'
            w.set(314+u,62-v,218+round(1.45*sin(u*.46)),b)
    # Fragments of the circular Roman shrine aligned with the Parthenon.
    for i in range(18):
        x,z=258+round(6*cos(i*pi/9)),203+round(6*sin(i*pi/9))
        w.set(x,43,z,TRIM)
        w.set(x,44,z,'quartz_slab')
        if i%3==0:w.box(x,44,z,x,44+(i%5)//2,z,'quartz_pillar')
    sign(w,265,43,208,'罗马与奥古斯都','圆殿遗迹')
    # A lithic garden of sorted column drums and blocks awaiting conservation.
    r=Random(8924)
    for a,b,nx,nz in ((103,183,5,3),(110,178,4,1),(267,181,6,4),(256,220,8,4),(205,155,4,2),(117,213,4,2),(194,243,3,2)):
        for i in range(nx):
            for j in range(nz):
                x,z=a+i*3,b+j*3
                if w.get(x,44,z)!='minecraft:air':continue
                if r.random()<.4:
                    w.box(x,44,z,x+1,44,z,'quartz_pillar',axis='x')
                else:
                    w.set(x,44,z,r.choice((CROWN,'smooth_sandstone_slab','smooth_quartz_slab','chiseled_sandstone')))
                    if r.random()<.6:w.set(x+1,44,z,r.choice(['smooth_sandstone_slab','sandstone_slab']))
def spring(w):
    w.box(144,26,153,156,42,164,'tuff')
    w.box(146,27,154,154,40,162,'andesite')
    w.air(147,31,155,153,42,161)
    w.air(147,40,155,153,45,159)
    w.box(147,30,155,153,30,161,'mossy_stone_bricks')
    w.box(147,31,155,151,31,160,'water',level=0)
    w.box(152,31,155,153,31,161,'stone_bricks')
    for i in range(6):
        w.box(147,42-i,161-i,148,42-i,161-i,'stone_brick_stairs',facing='south')
    w.air(147,42,159,148,44,162)
    for i in range(6):
        w.air(147,43-i,161-i,148,44,161-i)
        w.box(147,42-i,161-i,148,42-i,161-i,'stone_brick_stairs',facing='south')
    w.box(147,37,155,153,37,155,'stone_bricks')
    for i in range(6):
        w.box(152,36-i,156+i,153,36-i,156+i,'stone_brick_stairs',facing='north')
    w.box(150,31,161,153,31,161,'stone_bricks')
    for x,z in ((147,155),(153,159),(149,161)):
        w.set(x,30,z,LIGHT)
        w.set(x,39,z,LIGHT)
    for x in range(146,155):w.set(x,44,154,'stone_brick_wall',east='low',west='low')
    for x in (146,154):w.box(x,44,155,x,44,161,'stone_brick_wall',north='low',south='low')
    w.box(149,44,160,153,44,160,'stone_brick_wall',east='low',west='low')
    w.box(147,43,162,148,43,162,'smooth_sandstone_stairs',facing='south')
    w.air(147,38,155,148,42,155)
    w.box(147,37,155,153,37,155,'stone_bricks')
    w.box(150,31,162,153,31,162,'stone_bricks')
    w.air(150,32,162,153,35,162)
    w.set(149,40,155,LIGHT)
    w.box(152,37,155,153,37,155,'stone_brick_stairs',facing='north')
    marker(w,21,145,163,'迈锡尼喷泉','岩隙汲水阶梯',face='south')
def build(w):
    approach(w);gateway(w);smaller(w);spring(w)


