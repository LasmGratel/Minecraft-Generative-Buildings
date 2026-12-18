
"""Volkswagen Wolfsburg canal-front interpretation. Run build.py to export."""
from math import sqrt, sin, cos, pi
from random import Random
import staff
from assembly import build_assembly,car

R='rechiseled:'
U='yuushya:'
BRICK=U+'red_bricks'
RIB=R+'granite_bricks'
BASE=R+'cobbled_deepslate_pillar'
TRIM='polished_deepslate'
ROOF=R+'basalt_tiles'
SHEET=R+'iron_block_sheets'
STEEL=R+'iron_block_reinforced'
BEAM=R+'netherite_block_beams'
STONE=R+'stone_smooth_large_tiles'
AND=R+'andesite_tiles'
GLASS='gray_stained_glass'
BLUE='blue_concrete'
ICE='light_blue_stained_glass'
LAMP='sea_lantern'
COPPER='waxed_cut_copper'
OAK=R+'oak_planks_flooring'
WHITE=R+'quartz_block_tiles'

def patch(w,x,y,z,X,Z,m,accents,seed=515,rate=.2):
    w.box(x,y,z,X,y,Z,m)
    r=Random(seed+x+y+z)
    for i in range(int((X-x+1)*(Z-z+1)*rate)):
        w.set(r.randint(x,X),y,r.randint(z,Z),r.choice(accents))

def glassfront(w,x,X,y,Y,z,glass=GLASS,gap=5):
    w.box(x,y,z,X,Y,z,glass)
    for i in range(x,X+1,gap):w.box(i,y,z,i,Y,z,TRIM)
    for h in range(y+2,Y,3):w.box(x,h,z,X,h,z,BEAM)

def tree(w,x,z,h=8,kind='oak',dy=4,seed=0):
    r=Random(9001+x+z+seed)
    w.box(x,dy+1,z,x,dy+h-1,z,'stripped_'+kind+'_log',axis='y')
    for bx,bz in ((-1,0),(1,1),(0,-1),(-1,1)):
        cy=dy+h+r.choice([-2,-1,0,1,2])
        cx,cz=x+bx*r.randint(1,3),z+bz*r.randint(1,3)
        w.line((x,cy-3,z),(cx,cy-1,cz),kind+'_log',axis='x' if bx else 'z')
        for by in range(-2,3):
            for ix in range(-3,4):
                for iz in range(-3,4):
                    if 0<=cx+ix<218 and 0<=cz+iz<178 and ix*ix+iz*iz+by*by*2+r.random()*3<10 and w.get(cx+ix,cy+by,cz+iz)=='minecraft:air':
                        w.set(cx+ix,cy+by,cz+iz,kind+'_leaves',persistent=True,distance=1)
    w.set(x,dy+h,z,kind+'_leaves',persistent=True)

def pole(w,x,z,dx=1,dz=0,y=4):
    w.set(x,y+1,z,TRIM)
    w.box(x,y+2,z,x,y+6,z,'polished_basalt',axis='y')
    w.box(x,y+6,z,x+2*dx,y+6,z+2*dz,BEAM)
    w.set(x+2*dx,y+5,z+2*dz,'lantern',hanging=True)
    w.set(x+2*dx,y+6,z+2*dz,'polished_blackstone_slab')

def chairrun(w,x,X,z,face='south'):
    w.box(x,5,z,X,5,z,'dark_oak_stairs',facing=face)
    for i in (x,X):w.set(i,5,z,'dark_oak_stairs',facing=face,shape='outer_right' if i==X else 'outer_left')

def site(w):
    # Template-specific terrain keeps the unbuilt air outside the volume sparse.
    w.box(0,0,0,217,1,177,'stone')
    w.box(0,2,0,217,3,158,'dirt')
    patch(w,0,4,0,217,158,'grass_block',('grass_block','coarse_dirt','moss_block'),rate=.095)
    w.box(0,2,159,217,4,159,TRIM)
    w.box(0,2,160,217,3,173,'water')
    w.box(0,1,160,217,1,173,'gravel')
    w.box(0,2,161,217,2,172,'water')
    w.box(0,2,174,217,4,174,TRIM)
    patch(w,0,4,175,217,177,AND,('andesite',STONE),rate=.19)
    w.box(0,4,157,217,4,159,AND)
    w.box(0,4,155,217,4,155,TRIM)
    w.box(4,4,149,212,4,154,U+'asphalt')
    w.box(6,4,146,209,4,148,STONE)
    for x in range(7,210,8):w.box(x,4,152,x+2,4,152,'white_concrete')
    w.box(4,4,7,211,4,12,U+'asphalt')
    w.box(5,4,12,202,4,12,'light_gray_concrete')
    for x in range(8,200,8):w.box(x,4,9,x+2,4,9,'white_concrete')
    w.box(5,4,10,10,4,150,U+'asphalt')
    w.box(198,4,12,211,4,149,U+'asphalt')
    for z in range(15,147,8):w.box(205,4,z,205,4,z+2,'white_concrete')
    for x in (10,27,48,71,90,107,142,161,182,207):
        w.box(x-2,4,155,x+2,4,157,'moss_block')
        for xx in range(x-2,x+3):
            w.set(xx,5,155,'polished_andesite_slab')
            w.set(xx,5,158,'polished_andesite_slab')
        tree(w,x,156,h=7+(x%3),kind='birch' if x%3 else 'oak')
    for x in (17,39,59,80,98,112,136,153,172,194,213):
        pole(w,x,157,dz=-1,dx=0)
        if x<211:chairrun(w,x-2,x+2,157)
    for x in range(1,217):
        if not 117<=x<=132:
            st={'east':x>1 and x!=133,'west':x<216 and x!=116}
            # East and west bars connect along the quay.
            w.set(x,5,159,'iron_bars',east=x<216 and x!=116,west=x>1 and x!=133)
        if x%9==0 and not 114<=x<=135:w.set(x,5,158,'lantern')
    # Broad bridge and protected crossing, with a blue inlay to guide visitors.
    w.box(117,4,148,132,4,177,AND)
    w.box(120,4,146,129,4,177,WHITE)
    w.box(124,4,145,125,4,177,BLUE)
    for x in (117,132):
        w.box(x,3,159,x,4,174,RIB)
        for z in range(159,175):
            if (z-159)%5==0:
                w.set(x,5,z,TRIM);w.set(x,6,z,'lantern')
            else:w.set(x,5,z,'iron_bars',north=True,south=True)
    for x in range(117,133,2):
        w.box(x,4,149,x,4,153,'white_concrete')
    for x in (101,143):
        for z in (147,153):
            w.set(x,5,z,'polished_blackstone_wall')
    # Loading yard and staff terrace landscaping.
    for x in range(15,196,12):pole(w,x,7,dx=0,dz=1)
    for z in range(18,139,12):pole(w,214,z,dx=-1)
    for x in (14,19,36,61,81,103,187,193):
        for z in (6,156):
            if z==156 and x not in (14,19,193):continue
            w.set(x,4,z,'moss_block')
    for z in range(25,95,14):
        w.box(208,4,z,213,4,z,'white_concrete')
        car(w,210,5,z+5,['white','cyan','red','blue'][(z//7)%4],'south', 'estate')
    for z in (29,49,69,89,110,132):tree(w,3,z,h=6,kind='birch')
    for z in range(13,146):
        if z not in range(93,101):w.set(12,5,z,'iron_bars',north=z>13,south=z<145)
    for z in (24,54,84,119):chairrun(w,7,9,z)

def mill(w):
    # Recessed brick warehouse base and a band of glazing under each sheet-metal roof.
    w.box(14,4,14,194,4,99,STONE)
    w.box(14,5,14,194,7,99,RIB)
    w.box(15,5,15,193,7,98,'air')
    w.cut('factory interior',14,5,14,194,20,102)
    for z in (14,98):
        w.box(14,8,z,194,19,z,SHEET)
        glassfront(w,15,193,9,15,z,glass=GLASS,gap=6)
        w.box(14,8,z,194,8,z,BLUE)
        for x in range(14,195,18):
            w.box(x,5,z,x,21,z,RIB)
            w.box(x,16,z,x,19,z,BEAM)
    for x in (14,194):
        w.box(x,5,15,x,21,97,SHEET)
        w.box(x,8,15,x,8,97,BLUE)
        w.box(x,11,15,x,16,97,GLASS)
        for z in range(14,99,7):
            w.box(x,5,z,x,18,z,RIB)
        for z in range(14,99,14):
            w.box(x,9,z,x,9,z+5,STEEL)
    # Ten sawtooth roof sections with north-facing clerestories.
    for i,x in enumerate(range(14,194,18)):
        for u in range(18):
            dy=u//3
            w.box(x+u,21+dy,14,x+u,21+dy,98,ROOF if u not in (0,3,6,9,12,15) else TRIM)
            w.box(x+u,20,14,x+u,20+dy,14,SHEET)
            w.box(x+u,20,98,x+u,20+dy,98,SHEET)
        w.box(x+17,21,15,x+17,25,97,'light_gray_stained_glass')
        for z in range(15,99,7):
            w.box(x+17,21,z,x+17,25,z,BEAM)
        for z in (16,34,56,78,97):
            w.box(x,19,z,x+17,19,z,BEAM)
            if i in (0,2,3,5,6,8,9):
                w.box(x,5,z,x,20,z,STEEL)
                w.box(x,5,z,x,6,z,'yellow_concrete')
            for u in (3,9,15):
                w.box(x+u,18,z,x+u+1,18,z,'ochre_froglight',axis='x')
    w.box(194,21,14,194,24,98,ROOF)
    for x in (23,40,58,75,92,111,148,172,185):
        w.box(x-3,5,14,x+3,10,14,'air')
        for z in (13,14):
            w.box(x-4,11,z,x+4,11,z,BEAM)
            w.box(x-3,11,z,x+3,11,z,'ochre_froglight',axis='x')
        for j in range(-3,4):
            if x not in (23,75,111,148) or j>1:
                w.box(x+j,5,14,x+j,9,14,R+'iron_block_lines')
        if x in (23,75,111,148):
            w.box(x-3,4,11,x+3,4,15,AND)
    w.box(119,5,98,127,9,98,'air')
    w.box(120,12,98,126,16,98,'air')
    w.box(119,4,98,127,4,103,STONE)

def facade(w):
    w.box(23,4,102,193,4,145,AND)
    w.cut('brick range',23,5,102,194,26,146)
    # Three levels within the workers' brick wing.
    for y in (4,11,18,25):
        w.box(24,y,103,111,y,145,OAK if y!=25 else ROOF)
    w.box(23,5,102,23,25,145,BRICK)
    w.box(111,5,102,111,24,145,BRICK)
    for z in (102,145):
        w.box(23,5,z,111,25,z,BRICK)
        for y in (5,10,17,24):
            w.box(23,y,z,112,y,z,RIB)
        for x in range(24,111,8):
            w.box(x,5,z,x,25,z,RIB)
            for t in (6,13,20):
                glassfront(w,x+1,min(x+6,110),t,t+3,z,gap=3)
                w.box(x+1,t-1,z,x+6,t-1,z,RIB)
    for z in range(105,145,7):
        w.box(23,6,z,23,9,z+4,GLASS)
        w.box(23,13,z,23,16,z+4,GLASS)
        w.box(23,20,z,23,23,z+4,GLASS)
        w.box(23,5,z-1,23,25,z-1,RIB)
    for x in (22,112):w.box(x,25,102,x,26,146,TRIM)
    for z in (101,146):w.box(22,25,z,112,26,z,TRIM)
    for x in range(27,110,10):
        w.box(x,25,114,x+4,26,115,STEEL)
        w.box(x,27,114,x+4,27,115,BEAM)
        w.box(x,25,136,x+4,26,137,RIB)
        w.box(x,27,136,x+4,27,137,TRIM)
    # Glass lobby doorcuts, ground-floor service passage and elevated link.
    for y in (4,11):
        w.box(111,y+1,123,112,y+4,129,'air')
        w.box(108,y,123,116,y,129,AND)
    for z in (102,145):
        w.box(62,5,z,67,9,z,'air')
        for x in (61,68):w.box(x,5,z,x,10,z,TRIM)
    w.box(61,4,145,68,4,151,AND)
    w.box(61,10,145,68,10,147,TRIM)
    for x in range(62,68):w.set(x,9,146,LAMP)

def stairs_east(w,x,y,z,steps,width=3):
    for i in range(steps):
        for dz in range(width):
            w.box(x+i,4,z+dz,x+i,y+i,z+dz,BEAM)
            w.set(x+i,y+i,z+dz,'polished_andesite_stairs',facing='east')
        w.set(x+i,y+i+1,z-1,'iron_bars',east=True,west=True)
        w.set(x+i,y+i+1,z+width,'iron_bars',east=True,west=True)

def plinth(w,x,z,color,facing,style,name,details):
    w.box(x-4,4,z-4,x+4,4,z+4,BLUE)
    w.box(x-4,5,z-4,x+4,5,z+4,WHITE)
    for dx,dz in [(4,4),(4,-4),(-4,4),(-4,-4)]:
        w.set(x+dx,5,z+dz,LAMP)
    car(w,x,6,z,color,facing,style)
    w.set(x+4,6,z+4,BEAM)
    w.sign(x+4,6,z+5,'south',[name,details],wood='warped')

def museum(w):
    # Ground-floor exhibition and its two-storey steel and glass atrium.
    w.box(112,4,103,154,4,145,WHITE)
    w.box(112,4,104,153,4,144,'smooth_stone')
    w.box(123,4,96,126,4,151,AND)
    for x in (122,127):w.box(x,4,99,x,4,150,BLUE)
    w.box(112,5,102,154,23,102,BRICK)
    w.box(112,5,145,154,23,145,BRICK)
    w.box(113,5,145,135,21,145,ICE)
    glassfront(w,113,135,8,21,145,ICE,4)
    w.box(120,5,145,129,10,145,'air')
    for z in (143,144):
        w.box(117,11,z,133,12,z,BEAM)
        for x in range(119,134,3):w.set(x,11,z,LAMP)
    for x in (113,136,142,148,154):
        w.box(x,5,145,x,23,145,RIB)
    for x in (137,143,149):
        glassfront(w,x,x+4,6,19,145,GLASS,3)
        w.box(x,20,145,x+4,20,145,RIB)
    w.box(112,24,102,154,24,145,ROOF)
    w.box(116,24,107,149,24,140,ICE)
    for x in range(116,151,6):w.box(x,23,104,x,24,142,STEEL)
    for z in (106,123,140):w.box(115,24,z,151,24,z,BEAM)
    w.box(111,24,146,154,25,146,TRIM)
    w.box(112,23,146,135,23,146,BLUE)
    w.box(112,22,146,135,22,146,'white_concrete')
    w.box(154,5,102,154,23,145,BRICK)
    w.box(154,5,125,154,9,130,'air')
    w.box(119,5,102,127,10,102,'air')
    w.box(120,12,102,126,16,102,'air')
    w.box(122,4,99,126,4,102,WHITE)
    # East gallery with four exhibit cars, a cutaway chassis and interpretation panels.
    plinth(w,139,112,'yellow','south','beetle','Typ 1 · Käfer','经典甲壳虫')
    plinth(w,139,126,'cyan','north','hatch','Golf Mk I','掀背车')
    plinth(w,139,138,'red','east','van','Typ 2 · Bus','经典运输车')
    plinth(w,118,111,'white','south','coupe','ID. · Studie','电动车概念')
    for x,z in ((116,137),(116,130),(151,108),(151,135)):
        w.box(x,5,z,x,6,z+1,BEAM)
        w.set(x,7,z,'lectern',facing='west' if x>130 else 'east')
        w.set(x,7,z+1,'lantern')
    for z,label in ((113,'Karosserie'),(126,'Montage'),(137,'Elektrik')):
        w.box(152,5,z-1,153,8,z+1,BLUE)
        w.box(151,7,z-1,151,8,z+1,'cyan_stained_glass')
        w.sign(151,6,z,'west',[label,'技术展板'],wood='warped')
        w.set(152,9,z,LAMP)
    for z,face in ((141,'south'),(134,'north')):
        w.set(125,10,z,BLUE)
        w.sign(125,10,z+(1 if face=='south' else -1),face,['WERKSFORUM','展览厅 / 访客入口'],wood='warped')
        w.box(124,11,z,126,11,z,STEEL)
    # Reception, bench, wayfinding and stepped route to the observation level.
    w.box(113,5,139,117,5,139,'stripped_dark_oak_log',axis='x')
    w.box(113,6,139,117,6,139,'smooth_quartz_slab',type='top')
    w.set(114,7,139,'potted_fern');w.set(116,7,139,'lectern',facing='south')
    chairrun(w,114,118,142,'north')
    w.box(113,5,124,113,9,128,BLUE)
    w.sign(114,8,126,'east',['← Personal','餐厅 / 休息室','宿舍在三层'],wood='warped')
    stairs_east(w,116,5,116,7,3)
    w.box(123,11,115,153,11,121,AND)
    w.box(123,11,104,129,11,120,AND)
    w.box(113,11,122,126,11,129,AND)
    w.box(124,11,115,128,11,128,AND)
    w.box(123,11,128,125,11,129,AND)
    for x in range(129,153):w.set(x,12,121,'iron_bars',east=True,west=True)
    for z in range(104,115):
        w.set(130,12,z,'iron_bars',north=True,south=True)
        w.set(122,12,z,'iron_bars',north=True,south=True)
    for z in (112,120):
        for x in range(131,154,6):
            w.set(x,11,z,LAMP)
    w.box(120,11,67,126,11,104,STEEL)
    w.box(121,11,67,125,11,102,AND)
    for z in range(67,101):
        for x in (120,126):
            w.set(x,12,z,'iron_bars',north=True,south=True)
        if z%6==0:
            w.set(121,11,z,LAMP);w.set(125,11,z,LAMP)
            if z in (72,84,96):
                for x in (120,126):
                    w.box(x,13,z,x,18,z,'chain',axis='y')
    w.box(119,11,59,127,11,67,STEEL)
    w.box(120,11,60,126,11,66,AND)
    for x in range(119,128):w.set(x,12,59,'iron_bars',east=True,west=True)
    for z in range(60,68):
        for x in (119,127):w.set(x,12,z,'iron_bars',north=True,south=True)
    w.box(122,13,59,124,15,59,BLUE)
    w.sign(123,14,60,'south',['Fertigung','装配俯瞰廊桥'],wood='warped')
    w.box(120,11,102,129,11,106,AND)
    for x,z in ((115,107),(115,136),(149,112),(148,137),(133,127)):
        w.box(x,21,z,x,23,z,'chain',axis='y')
        w.box(x-1,20,z,x+1,20,z,'ochre_froglight',axis='x')
        w.box(x-2,21,z,x+2,21,z,BEAM)

def turbine(w):
    # Powerhouse at the east end of the brick elevation.
    w.box(155,4,102,194,4,145,AND)
    w.box(155,5,102,194,24,102,BRICK)
    w.box(155,5,145,194,28,145,BRICK)
    w.box(194,5,103,194,28,145,BRICK)
    w.box(155,24,102,194,24,144,ROOF)
    w.box(155,25,120,194,28,145,BRICK)
    w.box(156,25,121,193,27,144,'air')
    w.box(154,29,119,195,29,146,ROOF)
    for z in (120,145):
        w.box(155,25,z,194,28,z,SHEET)
        if z==145:w.box(155,29,z,194,29,z,TRIM)
    for x in range(156,194,8):
        w.box(x,5,145,x,29,145,RIB)
        glassfront(w,x+1,min(x+6,193),7,21,145,GLASS,3)
        w.box(x+1,6,145,min(x+6,193),6,145,RIB)
        w.box(x+1,22,145,min(x+6,193),22,146,RIB)
    for z in range(107,143,7):
        w.box(194,7,z,194,21,z+4,GLASS)
        for y in (10,14,18):w.box(194,y,z,194,y,z+4,BEAM)
    w.box(155,5,126,157,9,130,'air')
    w.box(181,5,145,186,9,145,'air')
    w.box(181,10,145,186,10,147,TRIM)
    w.box(181,9,146,186,9,146,'ochre_froglight',axis='x')
    w.box(156,4,126,191,4,130,STONE)
    for z in (107,119,133,140):
        w.box(156,20,z,193,20,z,BEAM)
        for x in (163,175,188):w.set(x,19,z,'ochre_froglight',axis='x')
    # Open interiors show the rounded turbine casings, pipework and a service balcony.
    for x in (165,181):
        for z in (114,138):
            w.box(x-4,4,z-3,x+4,4,z+3,'yellow_concrete')
            w.box(x-3,5,z-2,x+3,5,z+2,BEAM)
            for zz in range(z-2,z+3):
                for dx in range(-3,4):
                    for dy in range(-3,4):
                        r=dx*dx+dy*dy
                        if r<=12:
                            w.set(x+dx,8+dy,zz,R+'iron_block_gears' if abs(zz-z)==2 and r<=6 else R+'iron_block_pipes' if abs(zz-z)==2 else STEEL)
            w.box(x,11,z,x+1,16,z,COPPER)
            w.box(x,16,z,x+7,16,z,COPPER)
            w.box(x+7,7,z,x+7,16,z,COPPER)
            w.box(x+6,13,z-1,x+7,13,z+1,STEEL)
            w.box(x-1,5,z+4,x+2,6,z+4,BLUE)
            w.set(x+1,7,z+4,'lantern')
            w.sign(x,6,z+5,'south',['Turbine','Kraftwerk'],wood='warped')
    w.box(188,11,104,193,11,141,STEEL)
    w.box(188,12,104,188,12,141,'iron_bars',north=True,south=True)
    for i in range(7):
        z=134-i
        for x in range(190,193):
            w.set(x,5+i,z,'polished_andesite_stairs',facing='north')
        w.set(189,6+i,z,'iron_bars',north=True,south=True)
        if i<6:w.box(190,6+i,z,192,13,z,'air')
    w.box(190,11,124,192,11,127,STEEL)
    # Four tall, hollow tapered red-brick stacks with belted collars.
    for i,x in enumerate((148,162,176,190)):
        z=112
        w.box(x-5,24,z-5,x+5,28,z+5,RIB)
        w.box(x-6,28,z-6,x+6,29,z+6,TRIM)
        for y in range(30,75):
            rad=5.05-(y-30)*.034
            collar=y in (30,31,68,69,73,74)
            for dx in range(-6,7):
                for dz in range(-6,7):
                    d=sqrt(dx*dx+dz*dz)
                    if rad-1.56<d<=rad+int(collar)*.55:
                        w.set(x+dx,y,z+dz,TRIM if y>=73 else RIB if collar or (dx+dz+y)%15==0 else BRICK)
        for dx,dz in ((0,3),(3,0),(-3,0),(0,-3)):
            w.set(x+dx,75,z+dz,'redstone_torch')
        w.cut('stack'+str(i),x-6,30,z-6,x+6,75,z+6)
    # Large round backlit badge on the canal elevation.
    x,y,z=174,18,147
    def monogram(a,b,k=.68):
        for p,q in zip(a,a[1:]):
            vx,vy=q[0]-p[0],q[1]-p[1]
            t=max(0,min(1,((b[0]-p[0])*vx+(b[1]-p[1])*vy)/(vx*vx+vy*vy)))
            if (b[0]-p[0]-t*vx)**2+(b[1]-p[1]-t*vy)**2<k*k:return True
        return False
    for dx in range(-9,10):
        for dy in range(-9,10):
            r=sqrt(dx*dx+dy*dy)
            if r<=9.35:
                if not (r>8.75 and (dx+dy)%2):w.set(x+dx,y+dy,z-1,BEAM)
                v=monogram([(-4,5),(0,-.1),(4,5)],(dx,dy),.8)
                vv=monogram([(-6,1),(-3.5,-5.2),(0,-1),(3.5,-5.2),(6,1)],(dx,dy),.8)
                w.set(x+dx,y+dy,z,LAMP if r>7.8 or v or vv else BLUE)

def detail(w):
    # Dock bumpers, painted orientation boards and lanterns at the street entrances.
    for x,z,face,body in (
        (125,144,'south',['VOLKSWAGEN','Wolfsburg Werk','访客入口']),
        (65,145,'south',['MITARBEITER','员工入口']),
        (183,145,'south',['KRAFTWERK','动力车间']),
        (126,100,'north',['PRODUKTION','装配车间']),
        (66,101,'north',['MITARBEITER','员工区']),
    ):
        dz=1 if face=='south' else -1
        w.box(x-2,9,z,x+2,9,z,BEAM)
        w.sign(x,9,z+dz,face,body,wood='warped')
    for x in (16,30,44,56,70,86,102,137,149,160,172,188):
        if x in (137,149,160,172,188):
            w.set(x,5,148,'polished_blackstone_wall')
            w.set(x,6,148,'lantern')
        if x<112 and x>=23:
            w.box(x,4,144,x,4,148,AND)
            w.set(x,5,147,'terracotta')
            w.set(x,6,147,'azalea_leaves',persistent=True)
    w.box(61,4,98,68,4,102,AND)
    w.box(61,5,98,68,9,98,'air')
    for z in (100,101):
        w.box(61,9,z,68,9,z,STEEL)
        for x in (62,67):w.set(x,8,z,LAMP)
    for x in (115,134):
        w.box(x,5,165,x,7,165,TRIM)
        w.set(x,8,165,'lantern')
    # Module staff lighting and every entrance retain clear walking height.
    for x,z in ((62,102),(67,102),(62,145),(67,145)):
        w.box(x,5,z,x,8,z,'air')

def build(w):
    site(w);mill(w);facade(w);museum(w);turbine(w)
    build_assembly(w)
    staff.build(w)
    detail(w)
    # Service gaps in the counter runs and cafeteria.
    for z in (108,113,118):
        w.box(30,5,z,31,7,z,'air')
    w.box(93,5,118,94,6,120,'air')
    # The open kitchen and east lobby meet a continuous ground floor.
    w.box(112,4,124,115,4,129,AND)
    # Ground route, outdoor air and canal can be set directly without a terrain cut over the entire footprint.
    w.cut('canal',0,4,160,217,5,173)
    w.cut('bridge access',116,5,146,133,10,177)


