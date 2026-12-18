
"""Central square, arcaded market hall, domed museum, souvenir stalls and fountains."""
from land import *
from math import floor
WOOD=R+'spruce_planks_flooring';OAK=R+'oak_planks_flooring'
BROWN='stripped_dark_oak_log';ARCH=U+'marble';RED='bricks';RED2=U+'red_bricks'
BLUE='cyan_terracotta';WINDOW='gray_stained_glass';LIME='smooth_sandstone'
TEAL='dark_prismarine';RIM='polished_tuff';TILE=R+'granite_paving'
def circle(w,x,y,z,r,b,inner=-1):
    for i in range(-int(r),int(r)+1):
        for j in range(-int(r),int(r)+1):
            if inner<hypot(i,j)<=r:w.set(x+i,y,z+j,b)
def table(w,x,z,tone='cyan',awning=False):
    for u,f in ((-2,'east'),(2,'west')):
        for v in (-1,1):
            w.set(x+u,6,z+v,U+'chair_'+tone+'_concrete',facing=f)
    for v in range(-1,2):
        w.set(x,6,z+v,'dark_oak_slab',type='top')
        if v:w.set(x,7,z+v,U+('small_coffee' if v==1 else 'pudding'),facing='north' if v==1 else 'south')
    if awning:
        w.box(x,7,z,x,10,z,'spruce_fence')
        for u in range(-3,4):
            for v in range(-3,4):
                if abs(u)+abs(v)>5:continue
                h=11 if abs(u)<2 and abs(v)<2 else 10
                w.set(x+u,h,z+v,'white_wool' if (u+v)%2 else tone+'_wool')
        w.set(x,12,z,'spruce_slab')
        w.set(x,9,z-2,'lantern',hanging=True)
    else:w.set(x,7,z,U+'potted_white_tulip',facing='south')
def dome(w,x,y,z,r,shallow=.71):
    # Closed, stepped red-tile shells with contrasting ribs on the main dome.
    for u in range(-r,r+1):
        for v in range(-r,r+1):
            d=hypot(u,v)
            if d>r+.44:continue
            t=round(sqrt(max(0,(r+.15)**2-d*d))*shallow)
            lower=round(sqrt(max(0,(r-.95)**2-d*d))*shallow) if d<r-.95 else 0
            rib=abs(u)==abs(v) or not u or not v
            w.box(x+u,y+lower,z+v,x+u,y+t,z+v,RED2 if rib else RED)
    w.set(x,y+round(r*shallow)+1,z,'chiseled_sandstone')
    w.set(x,y+round(r*shallow)+2,z,'lightning_rod',facing='up')
def cast(w,x,y,z):
    # A gallery maquette in weathered bronze. Stylised helmet, drape and round shield.
    circle(w,x,y,z,4,DRESSED);circle(w,x,y+1,z,3,TRIM)
    w.box(x-2,y+2,z-1,x+2,y+2,z+1,BRONZE)
    for g in (-1,1):
        w.box(x+g,y+3,z,x+g,y+5,z,'waxed_weathered_copper')
    w.box(x-2,y+4,z,x+2,y+7,z+1,BRONZE)
    for xx in (x-2,x,x+2):w.box(xx,y+4,z+1,xx,y+7,z+1,'waxed_weathered_cut_copper')
    w.box(x-1,y+7,z-1,x+1,y+11,z+1,BRONZE)
    w.box(x-1,y+8,z-1,x+1,y+8,z-1,'waxed_exposed_cut_copper')
    w.box(x-2,y+10,z,x+2,y+11,z,BRONZE)
    w.line((x-2,y+10,z),(x-4,y+8,z-1),'waxed_weathered_cut_copper')
    w.line((x+2,y+10,z),(x+3,y+8,z-1),'waxed_weathered_cut_copper')
    w.box(x-1,y+12,z-1,x+1,y+14,z+1,'waxed_weathered_copper')
    w.set(x,y+13,z-2,BRONZE)
    w.box(x-1,y+14,z-2,x+1,y+14,z+1,'waxed_oxidized_copper')
    w.box(x,y+15,z-1,x,y+16,z+2,GOLD)
    w.set(x,y+15,z+3,GOLD)
    for a in range(-2,3):
        for b in range(-2,3):
            if a*a+b*b<=6:w.set(x+3+a,y+7+b,z-2,'waxed_exposed_cut_copper' if a*a+b*b>=4 else TEAL)
    w.set(x+3,y+7,z-3,'gold_block')
    w.set(x-4,y+8,z-2,BRONZE)
    w.sign(x,y+1,z-4,'north',['雅典娜铜像','想象复原','参看山顶 04'])
def museum(w):
    # The low exhibition hall and three-domed porch echo the square landmark.
    x,z=231,71
    w.box(216,5,56,246,5,86,ARCH)
    w.box(218,5,58,244,5,84,R+'quartz_block_diagonal_tiles')
    for xx in (216,246):
        w.box(xx,6,56,xx,20,86,PINK)
        for zz in range(60,86,5):
            for j in (7,14):
                w.box(xx,j,zz-1,xx,j+3,zz+1,WINDOW)
                w.set(xx,j+4,zz,WINDOW)
                w.box(xx,j-1,zz-1,xx,j-1,zz+1,DRESSED)
    for zz in (56,86):
        w.box(216,6,zz,246,20,zz,PINK)
        for xx in (220,225,231,237,242):
            for j in (7,14):
                w.box(xx-1,j,zz,xx+1,j+3,zz,WINDOW)
                w.set(xx,j+4,zz,WINDOW)
                w.box(xx-1,j-1,zz,xx+1,j-1,zz,ARCH)
    for xx in (216,246):
        for zz in (56,86):
            w.box(xx-1,6,zz-1,xx+1,21,zz+1,DRESSED)
    for y in (12,20):
        for xx in (215,247):w.box(xx,y,56,xx,y,86,ARCH)
        for zz in (55,87):w.box(216,y,zz,246,y,zz,ARCH)
    w.box(215,21,55,247,21,87,RED2)
    circle(w,x,21,z,13,'air')
    for dy in range(5):circle(w,x,21+dy,z,14.4,PINK if dy<4 else ARCH,12.85)
    for i in range(12):
        t=i*pi/6
        for r in range(12,16):
            xx=x+round(r*cos(t));zz=z+round(r*sin(t))
            w.box(xx,22,zz,xx,24,zz,'orange_stained_glass')
    dome(w,x,26,z,15,.58)
    for xx in (221,231,241):
        w.box(xx-4,5,48,xx+4,5,56,MAR)
        for dx in (-5,5):
            w.box(xx+dx,6,48,xx+dx,13,48,'quartz_pillar')
            w.set(xx+dx,13,48,'chiseled_quartz_block')
            w.box(xx+dx,14,48,xx+dx,15,56,CROWN)
        for u in range(-4,5):
            q=10+round(sqrt(max(0,20-u*u)))
            w.box(xx+u,q,48,xx+u,16,48,CROWN)
            w.set(xx+u,q,48,ARCH)
            if abs(u)>2:w.set(xx+u,q-1,48,'quartz_stairs',half='top',facing='west' if u>0 else 'east')
        w.box(xx-5,16,47,xx+5,16,56,RED2)
        dome(w,xx,17,52,5,.57)
        w.box(xx,13,52,xx,15,52,'chain')
        w.set(xx,12,52,'lantern',hanging=True)
    w.air(229,6,55,233,12,56)
    w.air(229,6,86,233,11,87)
    for xx in (228,234):
        w.box(xx,6,55,xx,11,55,'quartz_pillar')
    w.box(228,12,55,234,12,55,TRIM)
    w.sign(231,12,54,'north',['民俗与铜艺馆','ΑΘΗΝΑ','雅典娜复原像'])
    for xx in (219,243):
        for zz in (60,66,72,78,83):
            w.box(xx-1,6,zz-1,xx+1,6,zz+1,TEAL)
            w.set(xx,7,zz,LIGHT)
            w.set(xx,8,zz,'decorated_pot' if zz%3 else 'chiseled_quartz_block')
            if zz%3==0:
                w.set(xx,9,zz,'quartz_pillar')
                w.set(xx,10,zz,'smooth_quartz_slab')
    for xx in (221,241):
        for zz in (61,81):
            w.box(xx,16,zz,xx,24,zz,'chain')
            w.set(xx,15,zz,LIGHT)
            w.set(xx,14,zz,'lantern',hanging=True)
    cast(w,231,5,71)
    w.box(231,28,71,231,34,71,'chain')
    for i in range(12):
        a=i*pi/6
        xx=231+round(8*cos(a));zz=71+round(8*sin(a))
        w.line((231,28,71),(xx,25,zz),'chain')
        w.set(xx,24,zz,'ochre_froglight')
    for xx in (223,239):
        w.box(xx-1,6,74,xx+1,6,74,'spruce_stairs',facing='south')
        w.box(xx-1,6,65,xx+1,6,65,'spruce_stairs',facing='north')
    w.cut('museum',216,6,56,246,26,86)
def market(w):
    # Ochre neoclassical market hall. Its giant round windows face the square.
    w.box(151,5,58,197,5,85,MAR)
    w.box(152,6,59,196,18,84,U+'yellow_worn_concrete')
    w.air(153,6,60,195,17,83)
    for z in (59,84):
        for xx in (157,165,173,181,189):
            w.box(xx-3,6,z,xx+3,12,z,WINDOW)
            for u in range(-3,4):
                arch=12+round(sqrt(12-u*u))
                w.box(xx+u,11,z,xx+u,arch-1,z,WINDOW)
                w.set(xx+u,arch,z,TRIM)
                w.set(xx+u,arch,z-1 if z==59 else z+1,TRIM)
                w.set(xx+u,11,z,'stripped_dark_oak_log',axis='x')
            w.box(xx,6,z,xx,14,z,BROWN)
            w.box(xx-4,6,z,xx-4,14,z,'quartz_pillar')
            w.box(xx-4,12,z-1,xx-4,13,z-1,CROWN)
        w.box(151,17,z,197,17,z,TRIM)
        w.air(171,6,z,175,10,z)
    for xx in (152,196):
        for zz in (63,70,77):
            w.box(xx,8,zz,xx,13,zz+3,WINDOW)
            w.box(xx,7,zz,xx,7,zz+3,TRIM)
            w.box(xx,15,zz-1,xx,15,zz+4,ARCH)
    for zz in range(57,87):
        d=min(zz-57,86-zz)
        dy=d//2
        w.box(150,19+dy,zz,198,19+dy,zz,RED2 if d%2 else 'brick_slab')
        # A continuous tile bed under every half-height course.
        if not d%2:w.box(150,18+dy,zz,198,18+dy,zz,RED)
        if dy:
            for xx in (152,196):w.box(xx,18,zz,xx,18+dy,zz,LIME)
        if d>11:w.box(152,19,zz,196,19,zz,'light_gray_stained_glass')
    for x in range(154,196,8):
        w.box(x,16,59,x,16,84,BROWN,axis='z')
        for z in (62,71,80):w.set(x,15,z,LIGHT)
    for z in (58,85):
        w.box(151,18,z,197,18,z,ARCH)
        for xx in (153,161,169,177,185,193):w.set(xx,17,z,'chiseled_quartz_block')
    for dx in range(-8,9):
        h=4-abs(dx)//2
        w.box(173+dx,19,58,173+dx,19+h,58,ARCH)
        w.set(173+dx,20+h,58,'brick_slab')
    w.box(172,19,57,174,21,57,TEAL)
    w.set(173,20,57,'chiseled_quartz_block')
    w.box(169,11,57,177,11,58,TEAL)
    w.sign(173,11,56,'north',['ΑΓΟΡΑ','拱廊市集','MARKET'])
    for x in (157,165,181,189):
        for z in (64,78):
            w.box(x-2,6,z-1,x+2,6,z+1,OAK)
            for dx in (-2,2):
                w.box(x+dx,7,z+1,x+dx,9,z+1,'spruce_fence')
            for i in range(-2,3):
                w.box(x+i,10,z-1,x+i,10,z+1,'white_wool' if i%2 else ('red_wool' if x%3 else 'cyan_wool'))
                w.set(x+i,7,z,('decorated_pot','pumpkin','melon','potted_azalea_bush',U+'bread_with_egg')[(x+i+z)%5])
            w.set(x,9,z,'lantern',hanging=True)
        for z in (68,73):w.set(x,5,z,LIGHT)
    w.box(172,5,57,174,5,86,R+'granite_diagonal_bricks')
    for x in (163,184):table(w,x,71,'white')
    w.cut('market',151,6,59,197,18,84)
def plaza(w):
    rng=Random(78)
    for x in range(146,267):
        for z in range(3,105):
            radius=hypot((x-198)*.65,z-16)
            d=(x+round(4*sin(z/7+x/23))+z//7)%14
            m=rng.choice([TILE,TILE,R+'granite_brick_paving',U+'square_brick','polished_granite',U+'smooth_sandtile'])
            if d==0 or (d==2 and z%3==1):m=ARCH
            if (x+2*z)%17==1:m=R+'diorite_paving'
            if (z in (46,54,93,101) or x in (150,263)):m=MAR
            if z in (47,53,94,100):m=PAVE
            if 48<=z<=52 or 95<=z<=99:m=U+'smooth_sandtile'
            if z>54 and 199<=x<=212:m=U+'smooth_sandtile' if x not in (201,210) else MAR
            w.set(x,5,z,m)
    for z in (6,45,91):
        for x in (152,168,195,214,244,262):
            if z!=45 or x not in (214,244):lamp(w,x,5,z)
    # Narrow turquoise basin and stepped fountain on the square.
    w.box(187,5,30,224,5,35,TRIM)
    w.box(188,4,31,223,4,34,'prismarine_bricks')
    w.box(188,5,31,223,5,34,'water',level=0)
    for x in range(189,224,5):
        w.set(x,4,32,'sea_lantern')
        w.set(x,5,32,'prismarine')
        w.set(x,6,32,'light_blue_stained_glass_pane')
    for z in (30,35):
        w.box(187,6,z,224,6,z,'smooth_quartz_slab')
    for x in (187,224):
        w.box(x,6,31,x,6,34,'smooth_quartz_slab')
    for x in (155,165,175,236,247,257):
        table(w,x,17,'white' if x%2 else 'red',True)
        table(w,x,30,'cyan' if x%3 else 'white',True)
        w.box(x-3,6,39,x+3,6,39,'spruce_stairs',facing='south')
    for x,z in ((150,10),(169,8),(180,21),(149,38),(183,43),(229,44),(241,24),(263,37),(260,8),(253,78),(259,62),(206,87)):
        w.box(x-1,5,z-1,x+1,5,z+1,'moss_block')
        garden(w,x,5,z,1 if x%2 else 3,6)
    for x,c in ((184,'red'),(194,'yellow'),(212,'blue'),(222,'orange')):
        w.box(x-2,6,10,x+2,6,12,WOOD)
        for i in (-2,2):w.box(x+i,7,11,x+i,9,11,'oak_fence')
        for i in range(-3,4):
            w.box(x+i,10,9,x+i,10,13,c+'_wool' if i%2 else 'white_wool')
        for i in (-1,0,1):w.set(x+i,7,12,('melon','pumpkin','decorated_pot','hay_block')[(x+i)%4])
        w.set(x,9,10,'lantern',hanging=True)
    for x,z in ((257,69),(256,83),(207,67)):
        table(w,x,z,'white',True)
    # Low colonnade fragments behind the museum at the mouth of the back alley.
    for x in (217,222,227,235,240,245):
        h=rng.randint(2,7)
        w.set(x,6,91,DRESSED)
        w.box(x,7,91,x,6+h,91,'quartz_pillar')
        w.set(x,7+h,91,'chiseled_sandstone')
    for x in range(150,264,7):
        for z in (49,98):w.set(x,5,z,LIGHT)
    sign(w,188,5,42,'ΜΟΝΑΣΤΗΡΑΚΙ','蒙纳斯提拉奇','市集广场',facing='north')
    sign(w,211,5,56,'教堂与市集 →','← 铜艺馆','卫城 ↑',facing='north')
    sign(w,210,5,91,'ACROPOLIS','卫城西门 →','南坡剧场 ←',facing='north')
def build(w):
    plaza(w);museum(w);market(w)
