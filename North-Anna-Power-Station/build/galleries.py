"""Kinetic-looking, deliberately static sculpture galleries for the North Anna build.

The rings, kinetic art, miniature dioramas and floor inlays are decorative.
Coordinates are absolute in the parent structure.
"""
from math import cos, sin, pi, hypot

R = 'rechiseled:'
STEEL = R+'iron_block_reinforced'
BRIGHT = R+'iron_block_smooth'
GEARS = R+'iron_block_gears'
RIB = R+'iron_block_lines'
IRON = R+'iron_block_pipes'
METAL = R+'netherite_block_smooth'
FRAME = R+'netherite_block_beams'
DARK = R+'netherite_block_indented'
DECK = R+'netherite_block_small_tiles'
COPPER = R+'waxed_copper_block_smooth'
COIL = R+'waxed_copper_block_lines'
PATINA = R+'waxed_oxidized_copper_block_smooth'
PERF = 'waxed_oxidized_copper_grate'
GLOW = 'sea_lantern'
AMBER = 'ochre_froglight'
MINT = 'verdant_froglight'
WHITE = 'white_concrete'
BLUE = 'cyan_concrete'
NAVY = 'blue_concrete'
GOLD = 'yellow_concrete'
ORANGE = 'orange_concrete'
BLACK = 'black_concrete'
TINT = 'light_blue_stained_glass'
CLEAR = 'light_gray_stained_glass'
CLOUD = 'smooth_quartz'
STONE = 'smooth_stone_slab'
LOW = 'polished_blackstone_slab'
CRATES = [R+c+'_planks_crate' for c in ('birch','spruce','warped','acacia','oak','dark_oak')]
DIRECTIONS = {'north':(0,-1),'south':(0,1),'west':(-1,0),'east':(1,0)}


def tile(w,x,z,xx,zz,material,y=5,**kw):
    w.box(x,y,z,xx,y,zz,material,**kw)


def card(w,x,z,lines,face='south',accent=BLUE,y=5):
    """Two-block printed enamel marker, viewed from the promenade."""
    dx,dz=DIRECTIONS[face]
    w.set(x,y+1,z,accent)
    w.set(x,y+2,z,METAL)
    w.sign(x+dx,y+2,z+dz,face,lines,wood='warped',color='white',glow=True)
    w.set(x,y+3,z,STONE,type='bottom')


def rectangle(w,x,z,X,Z,b,y=5):
    for u in (x,X): tile(w,u,z,u,Z,b,y)
    for v in (z,Z): tile(w,x,v,X,v,b,y)


def floor(w):
    """Embedded paving, terrazzo border and framing graphics."""
    for x1,x2 in ((45,107),(125,160),(171,191)):
        for z1,z2 in ((21,32),(42,53)):
            tile(w,x1,z1,x2,z2,'light_gray_concrete')
            rectangle(w,x1,z1,x2,z2,DECK)
            for x in range(x1+2,x2-1,4):
                for z in (z1,z2):
                    w.set(x,5,z,GOLD if x1!=45 else COPPER)
                    w.set(x+1,5,z,WHITE)
    tile(w,43,34,192,40,'smooth_stone')
    for z in (34,40):
        tile(w,43,z,192,z,BLUE)
        for x in range(46,193,6): w.set(x,5,z,GLOW)
    for x in range(45,192,9):
        tile(w,x,37,x+2,37,RIB)
    for x,X in ((114,122),(163,169)):
        tile(w,x,35,X,55,'smooth_stone')
        for u in (x,X):
            tile(w,u,40,u,55,BLUE)
            for z in (40,46,52): w.set(u,5,z,GLOW)
        core=(x+X)//2
        for y in (44,50):
            for d in (-2,-1,0,1,2):
                w.set(core+d,5,y+abs(d),BLUE)
        for dx in (-2,0,2): tile(w,core+dx,36,core+dx,38,PATINA)


def arc(w,x,y,z,r,d,b,s=0,e=360):
    """A flat, heavily sampled ribbon with a rounded cross-section."""
    for i in range(s*3,e*3+1):
        theta=i*pi/540
        for dr in range(d):
            a=round(x+(r-dr)*cos(theta))
            h=round(y+(r-dr)*sin(theta))
            w.set(a,h,z,b)


def ring_statue(w,x,r,tone,i):
    """A large suspended copper wreath and its porcelain moon."""
    z=25
    y=9+r
    w.box(x-r,6,22,x+r,6,29,DECK)
    w.box(x-r+1,7,23,x+r-1,7,28,STEEL)
    for d in (-1,1):
        for t in (22,29):
            w.set(x+d*(r-1),6,t,GLOW)
        p=x+d*(r-2)
        w.box(p-1,8,24,p+1,10,27,FRAME)
        w.box(p,11,24,p,12,27,STEEL)
        w.set(p,9,28,GEARS)
    for depth in range(-2,3):
        arc(w,x,y,z+depth,r,2,COIL if depth%2 else COPPER)
        if abs(depth)==2:
            arc(w,x,y,z+depth,r-2,1,tone)
    # Warm flashes move around the sweep of three sculptural concentric rings.
    for angle in range(0,360,30):
        rot=angle+5*i
        for t in (z-2,z+2):
            arc(w,x,y,t,r,2,AMBER if angle%90 else STEEL,rot,rot+3)
        ex=x+round((r-1)*cos(rot*pi/180))
        ey=y+round((r-1)*sin(rot*pi/180))
        w.box(ex,ey,z-1,ex,ey,z+1,STEEL)
    for d in (-1,1):
        w.box(x-1,y-1,z+d*2,x+1,y+1,z+d*2,tone)
        w.set(x,y,z+d*2,GLOW)
    for dx in range(-3,4):
        for dy in range(-3,4):
            dist=hypot(dx,dy)
            if dist<2.7:
                w.box(x+dx,y+dy,z-1,x+dx,y+dy,z+1,CLOUD if dist>2 else tone)
    for d in (-1,1):
        w.box(x-1,y-1,z+d*3,x+1,y+1,z+d*3,TINT)
        w.set(x,y,z+d*3,AMBER)
    # Fine suspension from crown to medallion.
    for u in (-1,1):
        w.box(x+u,y+3,z,x+u,y+r-2,z,'chain',axis='y')
    for dz in (-2,2):
        for u in (-3,3):
            xx=x+u
            y0=y+round((r*r-u*u)**0.5)
            w.box(xx,y0+1,z+dz,xx,31,z+dz,'chain',axis='y')
            w.set(xx,30,z+dz,GEARS)
    card(w,x,31,[f'A / 0{i}','变压器室',('铜之月','回声之环','霜之冠')[i-1],'COPPER'],accent=PATINA)
    for dx in (-r+1,r-1):
        w.set(x+dx,6,31,METAL)
        w.set(x+dx,7,31,'end_rod',facing='up')


def porcelain(w,x,z,h,tone):
    """Stepped ceramic totems, alternating porcelain and luminous lenses."""
    tile(w,x-1,z-1,x+1,z+1,DECK,6)
    w.set(x,7,z,STEEL)
    for y in range(8,8+h):
        if y%3==0:
            for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
                w.set(x+dx,y,z+dz,'smooth_quartz_slab',type='bottom')
        w.set(x,y,z,tone if y%3==0 else CLOUD)
    w.set(x,8+h,z,AMBER)
    w.set(x,9+h,z,'end_rod',facing='up')


def screen(w,x,z,phase):
    """A framed, luminous ceramic mosaic resembling a reflected aurora."""
    w.box(x-5,6,z,x+5,14,z,FRAME)
    for u in (-4,4):
        w.box(x+u,6,z-1,x+u,7,z-1,STEEL)
    for u in range(-4,5):
        upper=3+round(1.5*sin((u+phase)*0.9))
        for v in range(6):
            mat=(MINT if v==upper else PATINA if v==upper-1
                 else 'waxed_oxidized_copper' if v<upper-1 else 'gray_concrete')
            w.set(x+u,v+8,z,mat)
        if (u+phase)%3==0: w.set(x+u,14,z,GLOW)
    tile(w,x-4,z-2,x+4,z-2,BLUE,6)
    for u in range(-4,5):
        w.set(x+u,7,z-2,'smooth_quartz_stairs',facing='south',half='bottom')
    for u in (-3,0,3):
        w.set(x+u,8,z-2,'black_concrete')
        w.sign(x+u,8,z-3,'north',['','✦    ✦    ✦',('极光','冰川','长夜')[(u+3)//3]],wood='warped',color='light_blue',glow=True)


def spiral(w,x,z,n):
    """A free-standing illuminated coil preserved under a glass lantern."""
    radius=4
    for dx in range(-radius,radius+1):
        for dz in range(-radius,radius+1):
            d=hypot(dx,dz)
            if d>radius+0.25: continue
            w.set(x+dx,6,z+dz,FRAME if d>3.25 else STEEL)
            if 3.6<d<=4.25:
                w.set(x+dx,7,z+dz,COPPER)
                w.box(x+dx,8,z+dz,x+dx,20,z+dz,TINT if abs(dx)==4 else CLEAR)
                w.set(x+dx,21,z+dz,PATINA)
                w.set(x+dx,22,z+dz,PERF)
    for y in range(7,22):
        w.set(x,y,z,MINT if y%3 else AMBER)
        for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
            w.set(x+dx,y,z+dz,CLOUD if y%2==0 else GLOW)
    for i in range(720):
        a=2*pi*4*i/720+0.4*n
        dx=round(2.55*cos(a))
        dz=round(2.55*sin(a))
        w.set(x+dx,8+round(12*i/720),z+dz,COIL if i%180<120 else COPPER)
    tile(w,x-2,z-2,x+2,z+2,PERF,22)
    w.set(x,22,z,AMBER)
    for u in (-2,2):
        for v in (-2,2): w.box(x+u,23,z+v,x+u,31,z+v,'chain',axis='y')
    card(w,x,42,['A / 0'+str(5+n),'玻璃里的光','螺旋铜雕','SPIRAL'],'north',PATINA)


def copper_room(w):
    for i,(x,r,tone) in enumerate(((55,7,PATINA),(76,9,BLUE),(98,7,STEEL)),1):
        ring_statue(w,x,r,tone,i)
    for x in (45,66,87,107):
        for z in (23,28): porcelain(w,x,z,5+(x+z)%5,PATINA)
    screen(w,53,52,0)
    screen(w,66,52,3)
    for x in (47,52,57,62,67,72):
        porcelain(w,x,44,3+(x*7)%5,BLUE)
    card(w,59,42,['A / 04','瓷灯阵列','极光拼画','AURORA'],'north',PATINA)
    spiral(w,82,48,0)
    spiral(w,99,48,1)
    for x in (75,90,105):
        for z in (45,50):
            tile(w,x-1,z-1,x+1,z+1,STEEL,6)
            for dx in (-1,1): w.set(x+dx,7,z,GEARS)
            w.set(x,7,z,BLUE)
            w.set(x,8,z,'ochre_froglight')
            w.set(x,9,z,'cyan_stained_glass')
    # Glass transom with two broad gaps underneath.
    for z in (21,32,53):
        w.box(108,6,z,108,24,z,FRAME)
        w.set(108,8,z,PATINA)
        w.set(108,21,z,GLOW)
    w.box(108,21,21,108,22,53,PATINA)
    w.box(108,23,21,108,26,53,TINT)
    for z in range(22,53,4): w.set(108,21,z,GLOW)


def bridge(w):
    """Spanning observation deck. Both flights have matched stone railings."""
    tile(w,46,34,189,38,DECK,15)
    tile(w,46,35,189,37,'smooth_stone',15)
    for z in (34,38):
        tile(w,46,z,189,z,FRAME,14)
        for x in range(46,190):
            if (z==38 and 109<=x<=112) or (z==34 and 163<=x<=166):
                continue
            w.set(x,16,z,CLEAR)
            if x%6==0:
                w.set(x,15,z,GLOW)
                w.set(x,16,z,BLUE)
        for x in range(49,190,12):
            if x in range(106,116) or x in range(161,169): continue
            w.box(x,17,z,x,31,z,'chain',axis='y')
            w.set(x,16,z,STEEL)
            w.set(x,30,z,GEARS)
            w.set(x,14,z,AMBER)
    for x in (46,189):
        tile(w,x,34,x,38,CLEAR,16)
        for z in (34,38): w.set(x,16,z,BLUE)
    for x in range(48,189,6):
        tile(w,x,34,x,38,STEEL,14)
        w.set(x,14,36,GLOW)
    for x,z,delta,face in ((109,49,-1,'north'),(163,23,1,'south')):
        for n in range(10):
            y=6+n
            zz=z+n*delta
            tile(w,x,zz,x+3,zz,'polished_andesite_stairs',y,facing=face)
            if n>0: tile(w,x,zz,x+3,zz,FRAME,y-1)
            for u in (x-1,x+4):
                w.set(u,y,zz,BLUE if n%3 else GLOW)
                w.set(u,y+1,zz,CLEAR)
                if n>0: w.set(u,y-1,zz,FRAME)
        end=z+10*delta
        tile(w,x-1,end,x+4,end,STEEL,15)
        for u in (x-1,x+4):
            w.set(u,16,end,BLUE)
            w.set(u,14,end,FRAME)
        # The surface of the top stair connects to a flat landing.
        for n in (3,8):
            for u in (x-1,x+4):
                w.box(u,6,z+n*delta,u,4+n,z+n*delta,FRAME)
    card(w,108,51,['↑  2F','高架观景廊','铜环展馆','SKYWALK'],'south',BLUE)
    card(w,161,23,['↑  2F','高架观景廊','机库入口','SKYWALK'],'west',BLUE)


def hoist(w):
    """Freestanding, brightly painted travelling-bridge sculpture."""
    for z in (22,52):
        for x in (126,142,159):
            w.box(x,6,z,x,23,z,FRAME)
            w.box(x,6,z,x,8,z,GOLD)
            w.set(x,7,z,BLACK)
            for y in (11,17,22):
                w.set(x,y,z,STEEL)
                w.set(x,y,z+(1 if z==22 else -1),GLOW)
        tile(w,125,z,160,z,METAL,23)
        tile(w,125,z,160,z,GOLD,24)
        for x in range(126,161,4): w.set(x,23,z,GEARS)
    for x in (144,148):
        w.box(x,25,22,x,26,52,GOLD)
        tile(w,x,27, x,49,PERF,27)
        for z in range(22,53,3):
            w.set(x,25,z,BLACK)
            w.set(x,26,z,STEEL)
            w.set(x,24,z,AMBER)
        for z in (22,52):
            w.set(x,25,z,DARK)
            w.set(x,27,z,ORANGE)
    for z in (22,27,32,37,42,47,52):
        tile(w,144,z,148,z,STEEL,26)
    # The trolley presents a suspended rough-cut amethyst, not a working load.
    w.box(143,24,25,149,25,29,ORANGE)
    tile(w,144,26,148,28,METAL,23)
    for x in (144,148):
        for z in (25,29):
            w.box(x,19,z,x,23,z,'chain',axis='y')
            w.set(x,23,z,GEARS)
    tile(w,144,25,148,29,FRAME,18)
    tile(w,145,26,147,28,AMBER,18)
    for y in range(11,18):
        r=(1,2,3,3,3,2,2)[y-11]
        for dx in range(-r,r+1):
            for dz in range(-r,r+1):
                if abs(dx)+abs(dz)>r+1: continue
                mat='amethyst_block' if (dx+dz+y)%3 else 'purple_stained_glass'
                if dx==dz==0: mat=GLOW
                w.set(146+dx,y,27+dz,mat)
    for u in (144,148):
        w.set(u,17,27,STEEL)
    tile(w,142,23,150,31,DECK,6)
    rectangle(w,142,23,150,31,GOLD,6)
    for x in (143,149):
        for z in (24,30):
            w.set(x,7,z,AMBER)
            w.set(x,8,z,'end_rod',facing='up')
    card(w,146,32,['B / 01','悬浮紫晶','桥式吊车','LIFT'],'south',GOLD)


def toolbox(w,x,z,shade=BLUE):
    tile(w,x-2,z,x+2,z,DARK,6)
    tile(w,x-2,z,x+2,z,shade,7)
    tile(w,x-2,z,x+2,z,STONE,8,type='bottom')
    for dx in (-2,2):
        w.set(x+dx,8,z,GEARS)
    w.set(x,8,z,'cartography_table')
    w.set(x,9,z,'lantern',hanging=False)


def sled(w):
    """A fanciful maintenance bay for a bulbous exploration airship model."""
    tile(w,129,43,157,51,DECK,6)
    for z in (43,51):
        for x in range(129,158):
            w.set(x,6,z,GOLD if (x//2)%2 else BLACK)
    for x in (134,151):
        for z in (44,50):
            w.box(x-1,7,z,x+1,9,z,ORANGE)
            w.set(x,8,z,GEARS)
            tile(w,x-1,z-1,x+1,z+1,STEEL,10)
        tile(w,x,44,x,50,GOLD,9)
    for x in range(130,157):
        radius=1 if x in (130,156) else 2 if x in (131,132,154,155) else 3
        for dy in range(-radius,radius+1):
            for dz in range(-radius,radius+1):
                if dy*dy+dz*dz>radius*radius+1: continue
                mat=CLOUD
                if x in (134,151): mat=PATINA
                elif dy==0 and x%3==1: mat=GLOW
                elif dy==0: mat=BLUE
                elif dy>0 and 148<x<155: mat=TINT
                elif dy<0: mat=STEEL
                elif dy==3: mat=GOLD
                w.set(x,13+dy,47+dz,mat)
    for x in range(130,138):
        h=5-(x-130)//2
        w.box(x,14,47,x,14+h,47,ORANGE if x%2 else GOLD)
    for d in (-1,1):
        for k in range(3):
            z=47+(3+k)*d
            tile(w,138-k,z,146-2*k,z,WHITE,12)
            w.set(138-k,12,z,ORANGE)
            w.set(146-2*k,12,z,BLUE)
        w.set(138,12,47+5*d,AMBER)
        w.box(130,12,47+2*d,133,14,47+2*d,METAL)
        w.set(130,13,47+2*d,GLOW)
    for x in (136,148):
        for d in (-1,1):
            z=47+5*d
            w.box(x,6,z,x,10,z,FRAME)
            w.set(x,10,z,AMBER)
            w.set(x,11,z,'end_rod',facing='up')
    card(w,153,42,['B / 02','巡游艇机库','维护工位','THE SKIFF'],'north',ORANGE)
    for x in (125,160):
        for z in (44,49):
            w.box(x,6,z,x,9,z,METAL)
            w.set(x,7,z,GOLD)
            w.set(x,9,z,AMBER)
            w.set(x,10,z,'orange_stained_glass')


def hangar(w):
    hoist(w)
    sled(w)
    # Rolling cabinets, cutaway wheel sculptures and enamel work tables.
    for x in (132,155):
        toolbox(w,x,30,ORANGE)
        toolbox(w,x,23,BLUE)
        for z in (26,27):
            arc(w,x,11,z,4,2,FRAME)
            arc(w,x,11,z,2,1,STEEL)
            w.set(x,11,z,GLOW)
            for d in (-1,1):
                w.set(x+d,11,z,GEARS)
                w.set(x,11+d,z,GEARS)
        w.box(x-3,6,25,x+3,7,28,DECK)
        for dx in (-3,3): w.set(x+dx,8,26,GOLD)
    card(w,131,32,['B / 03','机械零件展','轮毂与轴承','CASTINGS'],'south',ORANGE)
    for x in (123,161):
        for z in (22,32,42,52):
            w.box(x,6,z,x,19,z,FRAME)
            w.box(x,6,z,x,8,z,GOLD)
            w.set(x,7,z,BLACK)
            w.set(x,17,z,AMBER)
        tile(w,x,22,x,52,FRAME,20)
        tile(w,x,22,x,52,STEEL,21)
        for z in range(24,52,4): w.set(x,20,z,GLOW)


def high_rack(w,x,z,n=4):
    """Orange beams, blue uprights and a mixed collection of art packing boxes."""
    height=6+4*n
    for u in (x,x+5,x+10,x+15):
        for d in (-1,1):
            w.box(u,6,z+d,u,height,z+d,NAVY)
            w.set(u,6,z+d,GOLD)
            w.set(u,7,z+d,BLACK)
            w.set(u,8,z+d,GOLD)
    for level in range(n+1):
        y=6+level*4
        tile(w,x,z-1,x+15,z+1,FRAME,y)
        for d in (-1,1):
            tile(w,x,z+d,x+15,z+d,ORANGE,y)
            for u in (x+2,x+7,x+12):
                w.set(u,y,z+d,GLOW)
        if level==n: continue
        for i in range(3):
            a=x+5*i+1
            for j in (0,1):
                seed=(a+j*7+z*11+level*13)
                if seed%11==0: continue
                cargo=CRATES[seed%len(CRATES)]
                if seed%8==0: cargo=IRON
                if seed%10==0: cargo=GEARS
                w.box(a+2*j,y+1,z-1,a+2*j+1,y+1+seed%3,z+(seed%2),cargo)


def archives(w):
    for z,n in ((22,5),(30,4),(44,3),(52,5)): high_rack(w,174,z,n)
    # Illuminated sections of the archive, plus a small electric-looking trolley.
    for z in (26,48):
        for x in (173,190):
            w.box(x,6,z,x,10,z,STEEL)
            w.set(x,9,z,GEARS)
            w.set(x,11,z,GLOW)
        for x in range(175,190,4): w.set(x,5,z,GOLD)
    for x,z in ((182,26),(178,48)):
        tile(w,x-2,z-1,x+2,z+1,GOLD,6)
        for u in (-1,1):
            for d in (-1,1):
                w.set(x+u,6,z+d,DARK)
                w.set(x+u,7,z+d,BLUE)
        tile(w,x-1,z-1,x+1,z+1,CRATES[4],7)
        w.set(x+2,7,z,GLOW)
        w.set(x-2,7,z,'end_rod',facing='up')
    for z in (31,43):
        card(w,172,z,['C / 01','立体库房','作品装箱区','ARCHIVE'],'west',NAVY)
    for x in (172,190):
        for z in (21,31,43,53):
            w.box(x,14,z,x,31,z,'chain',axis='y')
            w.set(x,13,z,AMBER)
            w.set(x,12,z,'lantern',hanging=True)


def build(w):
    floor(w)
    copper_room(w)
    hangar(w)
    archives(w)
    bridge(w)

