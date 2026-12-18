"""Kanalwerk vehicle works. All coordinates absolute except for the vehicle helper.

The four western lines run east-west. The low north-south route at x=64 is
bridged by two hanging transfer trolleys and is open to workers below.
"""
from __future__ import annotations

R = 'rechiseled:'
STEEL = R+'iron_block_reinforced'
DRIVE = R+'iron_block_gears'
PLATE = R+'iron_block_sheets'
SILVER = R+'iron_block_smooth'
DUCT = R+'iron_block_pipes'
FRAME = R+'netherite_block_beams'
MOTOR = R+'netherite_block_indented'
BLACK = R+'netherite_block_smooth'
TIRE = R+'coal_block_circles'
DECK = R+'netherite_block_small_tiles'
WHITE = 'white_concrete'
DARK = 'gray_concrete'
YELLOW = 'yellow_concrete'
BLUE = 'blue_concrete'
CYAN = 'cyan_concrete'
ORANGE = 'orange_concrete'
LAMP = 'sea_lantern'
CRATES = [R+f'{s}_planks_crate' for s in ('spruce','oak','birch','jungle','dark_oak','warped')]
TOP = 'smooth_stone_slab'
LOW = 'polished_blackstone_slab'
AXES = {'east':(1,0),'south':(0,1),'west':(-1,0),'north':(0,-1)}


def car(w,x,y,z,color='red',facing='east',style='hatch',stage='finished',roof=True):
    """Place a 7 x 3 car, centered on the middle wheel-height block.

    The tires are at y, the cabin at y+2. The thin cloth roof at y+3 is
    omitted only with roof=False. 'frame', 'shell' and 'paint' are
    progressively more complete versions for the manufacturing line.
    """
    dx,dz=AXES[facing]
    def put(u,v,h,b,**states):
        w.set(x+dx*u-dz*v,y+h,z+dz*u+dx*v,b,**states)

    bare=stage in ('frame','shell')
    finished=stage=='finished'
    body=STEEL if bare else color+'_concrete'
    back={'estate':-3,'van':-3,'coupe':-1,'beetle':-2}.get(style,-2)
    front=2 if style=='van' else 1
    # Tire sidewalls, side skirts, axles and bumpers.
    for u in range(-3,4):
        put(u,0,0,DRIVE if abs(u)==2 else BLACK)
        for v in (-1,1):
            if abs(u)==2:
                put(u,v,0,TIRE if finished else MOTOR)
            elif abs(u)==3:
                put(u,v,0,TOP if finished else LOW,type='top')
            else:
                put(u,v,0,LOW,type='top')
    for u in range(-3,4):
        for v in (-1,1):
            put(u,v,1,body)
        if u<back+1 or u>=front:
            put(u,0,1,body)
        elif finished:
            put(u,0,1,'polished_blackstone_stairs',facing=list(AXES)[(list(AXES).index(facing)+2)%4])
        else:
            put(u,0,1,DECK)
    if stage=='frame':
        for u in (-1,1):
            for v in (-1,1):
                put(u,v,1,DRIVE)
        return
    if finished:
        for v in (-1,1):
            put(3,v,1,'ochre_froglight',axis='x' if dx else 'z')
            put(-3,v,1,'red_stained_glass')
        put(3,0,1,MOTOR)
        put(-3,0,1,body)
        # Two slim windshield bezels and a rear quarter pillar.
        for u in range(back,front+1):
            for v in (-1,0,1):
                if abs(v) and u==back and style not in ('coupe','beetle'):
                    put(u,v,2,body)
                elif u in (front,back) or abs(v):
                    put(u,v,2,'gray_stained_glass' if style!='van' else 'light_gray_stained_glass')
                else:
                    put(u,v,2,'black_carpet' if u==front-1 else 'gray_stained_glass')
    else:
        for u in (back,front):
            for v in (-1,1):
                put(u,v,2,body)
        # Roof skin is a thin metal sheet over the open window frames.
        for v in (-1,0,1):
            for u in range(back+1,front):
                put(u,v,2,'smooth_stone_slab',type='top')
        for u in (back,front):
            put(u,0,2,'smooth_stone_slab',type='top')
        return
    if roof:
        top='white_carpet' if style in ('beetle','van') else color+'_carpet'
        if style=='coupe': top='black_carpet'
        for u in range(back,front+1):
            for v in (-1,0,1):
                put(u,v,3,top)


def strip(w,x1,z1,x2,z2,b,y=4):
    w.box(x1,y,z1,x2,y,z2,b)


def platforms(w):
    """Set-in floor markings, protected cross aisles and vehicle routes."""
    for x in (32,36,60,69,117,129,162,171,191):
        strip(w,x,16,x,95,YELLOW)
    for z in (16,32,36,54,58,76,80,94):
        for a,b in ((36,60),(69,117),(129,162),(171,191)):
            strip(w,a,z,b,z,YELLOW)
    for z in (34,56,78):
        for x in range(17,192,6):
            if not 115<=x<=128: strip(w,x,z,x+1,z,WHITE)
    for x in (64,166):
        strip(w,x-2,15,x+3,96,'light_gray_concrete')
        for edge in (x-2,x+3): strip(w,edge,15,edge,96,WHITE)
        for z in (34,56,78):
            for offset in (-2,0,2):
                strip(w,x+offset,z-1,x+offset,z+1,WHITE)
        for z in (19,27,41,49,63,71,83,91):
            strip(w,x,z,x+1,z,WHITE)
    for z in (25,47,69,88):
        for x in (16,20,24,28): strip(w,x,z,x+1,z,WHITE)
        for x in range(15,32,2):
            for d in (-4,4): w.set(x,4,z+d,YELLOW)
    # A continuous blue band identifies the public route through the works.
    strip(w,119,15,127,96,DARK)
    strip(w,120,15,126,96,'light_gray_concrete')
    for x in (119,127):
        strip(w,x,15,x,96,BLUE)
        for z in range(18,96,6):
            w.set(x,4,z,LAMP)
    for z in (21,43,65,87):
        for x in range(121,126):
            w.set(x,4,z+abs(x-123),BLUE)
            w.set(x,4,z+abs(x-123)+2,BLUE)
    for z in (34,56,78):
        for x in (118,120,122,124,126,128):
            strip(w,x,z-1,x,z+1,WHITE)
    for x in (36,60,69,117,129,162,171,191):
        for z in (16,32,36,54,58,76,80,94):
            w.set(x,4,z,BLACK)
            if x!=191 and x!=117:
                w.set(x+1,4,z,YELLOW)


def rail(w,a,b,z,accent=BLUE,deck=5):
    """Continuous roller conveyor with paired narrow carrier tracks."""
    for dz in (-2,2):
        strip(w,a,z+dz,b,z+dz,accent,deck)
        for x in range(a,b+1,3):
            w.set(x,deck,z+dz,DRIVE if (x-a)%9 else LAMP)
    strip(w,a,z-1,b,z+1,DECK,deck)
    for x in range(a,b+1,2):
        strip(w,x,z-1,x,z+1,STEEL,deck)
    for x in range(a,b+1,6):
        w.set(x,deck,z,MOTOR)
    for x in (a,b):
        for dz in range(-2,3):
            w.set(x,deck,z+dz,YELLOW if dz%2 else BLACK)


def beacon(w,x,y,z,shade='lime'):
    w.set(x,y,z,MOTOR)
    w.set(x,y+1,z,LAMP)
    w.set(x,y+2,z,shade+'_stained_glass')


def panel(w,x,z,lines,facing='south',accent=BLUE,bottom=5):
    """Operator station with work-order card and raised status lamps."""
    dx,dz=AXES[facing]
    w.set(x,bottom,z,accent)
    w.set(x,bottom+1,z,STEEL)
    w.set(x,bottom+2,z,BLACK)
    w.sign(x+dx,bottom+2,z+dz,facing,lines,wood='warped',color='white',glow=True)
    w.set(x+dx,bottom+1,z+dz,'stone_button',face='wall',facing=facing,powered=False)
    w.set(x,bottom+3,z,'lime_stained_glass')
    w.set(x,bottom+4,z,'end_rod',facing='up')


def rack(w,a,b,z,h=3,seed=0):
    """Blue uprights, safety orange bearers, crated parts and local lamps."""
    ceiling=5+h*3
    for x in (*range(a,b,5),b):
        if b-x==1: continue
        for dz in (-1,1):
            w.box(x,5,z+dz,x,ceiling,z+dz,BLUE)
            w.set(x,5,z+dz,YELLOW)
        strip(w,x,z-1,x,z+1,FRAME,ceiling)
    for n in range(h):
        y=5+n*3
        strip(w,a,z-1,b,z+1,FRAME,y)
        for dz in (-1,1): strip(w,a,z+dz,b,z+dz,ORANGE,y)
        for i,x in enumerate(range(a+1,b-1,5)):
            cell=(i*7+seed+n*13)
            for j,u in enumerate((x,min(x+2,b))):
                if u>=b or ((cell+j*3)%11==0): continue
                end=min(u+1,b-1)
                depth=1 if (cell+j)%3 else 0
                tall=1 if (cell+3*j)%5 else 0
                cargo=CRATES[(cell+2*j)%len(CRATES)]
                if (cell+j)%6==0: cargo=DUCT
                if (cell+j)%8==0: cargo=TIRE
                w.box(u,y+1,z-depth,end,y+1+tall,z+depth,cargo)
        for x in range(a+2,b,10):
            for d in (-1,1): w.set(x,y,z+d,LAMP)
    strip(w,a,z-1,b,z+1,FRAME,ceiling)


def agv(w,x,z,heading=1,cargo=None):
    for dx in range(-2,3):
        for d in (-1,1):
            block=TIRE if abs(dx)==1 else YELLOW
            w.set(x+dx,5,z+d,block)
        w.set(x+dx,5,z,BLACK if abs(dx)<2 else YELLOW)
    for d in (-1,1):
        w.set(x+2*heading,5,z+d,LAMP)
    strip(w,x-1,z-1,x+1,z+1,TOP,6)
    if cargo:
        for dx in (-1,0,1): w.set(x+dx,6,z,cargo)
    w.set(x-2*heading,6,z,'lightning_rod',facing='up',powered=False)
    w.set(x-2*heading,7,z,'orange_stained_glass')


def forklift(w,x,z,sign=1):
    """A counterbalanced truck carrying a pair of fork tines."""
    for dx in range(-2,3):
        for dz in range(-1,2):
            w.set(x+sign*dx,5,z+dz,TIRE if abs(dx)==1 and dz else BLACK)
            w.set(x+sign*dx,6,z+dz,YELLOW if dx<0 or not dz else MOTOR)
    for side in (-1,1):
        for dx in (-1,1):
            w.box(x+sign*dx,7,z+side,x+sign*dx,8,z+side,'black_stained_glass')
        w.box(x+2*sign,6,z+side,x+2*sign,10,z+side,FRAME)
        strip(w,min(x+3*sign,x+4*sign),z+side,max(x+3*sign,x+4*sign),z+side,LOW,5)
        w.set(x+sign*2,8,z+side,DRIVE)
        w.set(x-sign*2,7,z+side,YELLOW)
    w.set(x,7,z,'polished_blackstone_stairs',facing='west' if sign==1 else 'east')
    w.set(x+sign,7,z,'lever',face='floor',facing='east',powered=False)
    strip(w,x-1,z-1,x+1,z+1,YELLOW,9)
    strip(w,x+sign*2,z-1,x+sign*2,z+1,DARK,10)
    w.set(x-sign,10,z,'orange_stained_glass')


def logistics(w):
    for i,z in enumerate((18,32,38,54,60,75,81,94)):
        rack(w,18,30,z,2 if i in (0,4,5,6) else 3,i)
    forklift(w,24,23)
    agv(w,28,49,1,CRATES[2])
    forklift(w,26,67,-1)
    agv(w,21,90,-1,DUCT)
    for i,z in enumerate((18,25,32)):
        rack(w,132,160,z,4 if i==0 else 3,i+3)
        rack(w,173,189,z,3 if i!=1 else 4,i+6)
    agv(w,140,21,1,CRATES[5])
    agv(w,178,28,-1,CRATES[0])
    panel(w,130,30,['08','Hochregal','高架仓库','Lager A'],'west',BLUE)
    for z in (21,28):
        for x in (133,159):
            w.box(x,15,z,x,18,z,FRAME)
        strip(w,132,z,160,z,STEEL,15)
        strip(w,132,z,160,z,YELLOW,16)
        x=152 if z==21 else 141
        strip(w,x-1,z-1,x+1,z+1,ORANGE,14)
        for dx in (-1,1):
            w.box(x+dx,10,z,x+dx,13,z,'chain',axis='y')
        strip(w,x-1,z,x+1,z,BLACK,9)
        strip(w,x-1,z,x+1,z,CRATES[1 if z==21 else 5],8)


def gantry(w,a,b,north,south,x,z,load_y=10,accent=YELLOW):
    """Bridge crane, runway, lights, chain fall and a spreader hook."""
    for zz in (north,south):
        for u in (a,b):
            w.box(u,5,zz,u,14,zz,FRAME)
            w.box(u,5,zz,u,6,zz,YELLOW)
            w.set(u,7,zz,BLACK)
            w.set(u,13,zz,STEEL)
        strip(w,a,zz,b,zz,DARK,14)
        strip(w,a,zz,b,zz,STEEL,15)
        for u in range(a+1,b,4): w.set(u,14,zz,LAMP)
        for u in (-1,1): w.set(x+u,16,zz,DRIVE)
    for u in (-1,1):
        strip(w,x+u,north,x+u,south,accent,16)
        for zz in range(north+1,south,4):
            w.set(x+u,16,zz,BLACK)
            w.set(x+u,17,zz,accent)
        w.box(x+u,17,north,x+u,17,south,TOP,type='bottom')
    strip(w,x-1,z-1,x+1,z+1,BLACK,15)
    strip(w,x-1,z-1,x+1,z+1,ORANGE,16)
    for u in (-1,1):
        w.set(x+u,15,z,DRIVE)
        w.box(x+u,load_y+1,z,x+u,14,z,'chain',axis='y')
    strip(w,x-1,z,x+1,z,accent,load_y)
    w.set(x,load_y,z,BLACK)
    w.set(x,load_y-1,z,'grindstone',face='ceiling',facing='east')


def coil(w,x,z,y=5,axis='z'):
    """A rolled steel billet with a hollow bore and two timber cradles."""
    for i in range(-2,3):
        for j in range(-2,3):
            if i*i+j*j>5 or (i==j==0): continue
            for k in range(-1,2):
                a,b=(i,k) if axis=='z' else (k,i)
                material=(STEEL if abs(i)+abs(j)>=2 else DUCT) if k else SILVER
                w.set(x+a,y+3+j,z+b,material)
    for i in (-1,1):
        for k in range(-1,2):
            a,b=(i,k) if axis=='z' else (k,i)
            w.set(x+a,y,z+b,'stripped_spruce_log',axis=axis)


def press(w,x,z,index):
    """A tandem press frame, opening over the still visible feed stock."""
    for side in (-1,1):
        for dx in (-4,4):
            a=x+dx
            zz=z+side*4
            w.box(a-1,5,zz-1,a+1,6,zz+1,FRAME)
            w.box(a,7,zz-1,a+1,13,zz+1,CYAN)
            w.box(a,7,zz+2*side,a,13,zz+2*side,STEEL)
            for y in (6,10,13): w.set(a, y,zz+2*side,YELLOW)
            w.set(a+1,8,zz+side,DRIVE)
            w.set(a+1,12,zz+side,LAMP)
        strip(w,x-4,z+4*side,x+5,z+4*side,CYAN,14)
        strip(w,x-4,z+4*side,x+5,z+4*side,DARK,15)
        strip(w,x-3,z+4*side,x+3,z+4*side,YELLOW,13)
    w.box(x-4,14,z-3,x+5,15,z+3,CYAN)
    for u in (-3,0,3):
        strip(w,x+u,z-4,x+u,z+4,DUCT,16)
        for side in (-1,1):
            w.set(x+u,16,z+side*4,MOTOR)
            w.set(x+u,13,z+side*3,LAMP)
    y=(8,10,9)[index]
    for u in (-2,2):
        for side in (-1,1):
            w.box(x+u,y+1,z+side*2,x+u,13,z+side*2,STEEL)
            w.set(x+u,12,z+side*2,FRAME)
    w.box(x-3,y,z-2,x+3,y+1,z+2,FRAME)
    for side in (-1,1):
        for u in range(-3,4):
            w.set(x+u,y,z+side*2,BLACK if u%2 else YELLOW)
    strip(w,x-3,z-1,x+3,z+1,SILVER,6)
    if index>=1:
        for side in (-1,1):
            strip(w,x-2,z+side,x+2,z+side,TOP,7)
    if index==2:
        for u in (-2,2): w.set(x+u,7,z,DRIVE)
    panel(w,x,z+5,[f'01 / {index+1:02}','Presswerk','冲压机','Blech'],'south',CYAN)


def body_transfer(w,x,z,style='hatch',paint=None):
    """Overhead, hook-suspended body moving over the factory cross-aisle."""
    for u in (-6,6):
        for dz in (-3,3):
            w.box(x+u,5,z+dz,x+u,15,z+dz,FRAME)
            w.box(x+u,5,z+dz,x+u,6,z+dz,YELLOW)
            w.set(x+u,14,z+dz,LAMP)
        strip(w,x+u,z-3,x+u,z+3,STEEL,15)
    for dz in (-1,1):
        strip(w,x-6,z+dz,x+6,z+dz,YELLOW,15)
        for u in (-2,2):
            w.set(x+u,14,z+dz,DRIVE)
            w.box(x+u,10,z+dz*2,x+u,13,z+dz*2,'chain',axis='y')
            w.set(x+u,14,z+dz*2,BLACK)
    for u in (-2,2):
        strip(w,x+u,z-2,x+u,z+2,FRAME,9)
        for dz in (-2,2): w.set(x+u,9,z+dz,ORANGE)
    car(w,x,10,z,paint or 'white','east',style,'paint' if paint else 'shell')


def stamp(w):
    for x,z in ((41,19),(41,24),(41,29),(48,19),(48,29)):
        coil(w,x,z)
    coil(w,53,24,6,'x')
    gantry(w,37,58,17,31,48,24,11)
    rail(w,70,115,24,CYAN)
    for i,x in enumerate((76,90,104)):
        press(w,x,24,i)
    w.box(112,6,23,115,6,25,STEEL)
    panel(w,116,26,['01','Presswerk','冲压车间','Stahl'],'east',CYAN)
    panel(w,54,30,['01 / A','Stahlband','钢卷库','Rollen'],'south',CYAN)
    strip(w,52,23,57,25,FRAME,5)
    # Long strip of stock linking the coil to the entrance of the press line.
    strip(w,55,23,57,25,SILVER,8)
    for x in (57,71):
        for dz in (-2,2):
            w.box(x,5,24+dz,x,11,24+dz,DARK)
            w.set(x,10,24+dz,YELLOW)
        strip(w,x,22,x,26,FRAME,10)
    for x in range(58,71):
        for z in (23,25):
            w.set(x,10,z,DUCT if x%3 else MOTOR)
        strip(w,x,23,x,25,PLATE,11)
    for x,y in ((56,9),(70,9),(71,8),(72,7)):
        strip(w,x,23,x,25,SILVER,y)


def robot(w,x,z,d,pose=0,tool='weld'):
    """Six-axis robot facing the conveyor at z. d is the side of the line."""
    q=z+d*5
    # Ribbed swivel base with four anchor bolts.
    strip(w,x-1,q-1,x+1,q+1,DECK,5)
    for dx in (-1,1):
        for dz in (-1,1):
            w.set(x+dx,5,q+dz,STEEL)
    w.set(x,6,q,MOTOR)
    w.set(x,7,q,ORANGE)
    sign=1 if pose%2==0 else -1
    n=pose%3
    h=10+(n==1)
    for u in (-1,1):
        w.set(x+u,7,q,DRIVE)
    w.set(x,8,q,ORANGE)
    w.set(x,8,q+d,ORANGE)
    w.set(x,9,q+d,ORANGE)
    if h==11:
        w.set(x,10,q+d,ORANGE)
    # Carbon cable loop runs along the aft edge of the arm.
    w.box(x-sign,8,q+d,x-sign,h-1,q+d,'chain',axis='y')
    w.set(x,h,q+d,MOTOR)
    for u in (-1,1): w.set(x+u,h,q+d,ORANGE)
    # Changing reach and wrist angle distinguish each nest.
    w.set(x,h,q,ORANGE)
    w.set(x,h,q-d,ORANGE)
    w.set(x+sign,h,q-d,ORANGE)
    w.set(x+sign,h,q-2*d,ORANGE)
    w.set(x+sign,h-1,q-2*d,ORANGE)
    w.set(x+sign,h,q-3*d,MOTOR)
    w.set(x+sign,h-1,q-3*d,DRIVE)
    w.set(x+sign,h-2,q-3*d,ORANGE)
    if tool=='weld':
        w.set(x+sign,h-3,q-3*d,'end_rod',facing='down')
    elif tool=='calibrate':
        w.set(x+sign,h-3,q-3*d,'lightning_rod',facing='down',powered=False)
    else:
        w.set(x+sign,h-3,q-3*d,'grindstone',face='ceiling',facing='east')
    w.set(x,h-1,q-d,'chain',axis='z')


def safety(w,a,b,z,accent=YELLOW):
    for d in (-1,1):
        zz=z+8*d
        for x in range(a,b+1):
            if (x-a)%12 in (8,9,10,11): continue
            if (x-a)%12 in (0,7) or x==b:
                w.box(x,5,zz,x,7,zz,accent)
                w.set(x,8,zz,LAMP)
            else:
                w.set(x,5,zz,DARK)
                w.box(x,6,zz,x,7,zz,'iron_bars',east=True,west=True)


def weld(w):
    rail(w,37,57,45,ORANGE)
    rail(w,71,116,45,ORANGE)
    for i,x in enumerate((42,53,76,87,98,110)):
        car(w,x,6,45,'light_gray','east','hatch' if i%3 else 'estate','frame' if i<2 else 'shell')
        for side in (-1,1):
            robot(w,x-2,45,side,i+int(side==1))
            if i in (0,2,4,5):
                robot(w,x+2,45,side,i+1+int(side==1))
        if i<5:
            strip(w,x+4,42,x+4,48,STEEL,5)
            for dz in (-3,3):
                w.set(x+4,6,45+dz,BLACK)
                w.set(x+4,7,45+dz,'lime_stained_glass')
    for a,b in ((37,56),(71,115)):
        safety(w,a,b,45)
    body_transfer(w,64,45)
    for x in (37,71,95):
        panel(w,x+9,52,['02','Karosserie','车身焊装','Roboter'],'south',ORANGE)
    panel(w,116,50,['02','Rohbau','白车身','Schweißen'],'east',ORANGE)
    # Auxiliary overhead air and power spine, kept above the articulation.
    for a,b in ((37,57),(71,115)):
        for dz in (-6,6):
            strip(w,a,45+dz,b,45+dz,DUCT,14)
            strip(w,a,45+dz+1,b,45+dz+1,BLUE,14)
            for x in range(a,b+1,8):
                w.box(x,15,45+dz,x,18,45+dz,FRAME)
                w.set(x,13,45+dz,LAMP)
            for x in range(a+2,b,11):
                w.box(x,12,45+dz,x,13,45+dz,'chain',axis='y')


def paint(w):
    rail(w,39,58,67,CYAN)
    rail(w,71,115,67,CYAN)
    body_transfer(w,64,67,'hatch','white')
    for x,c,style in ((45,'light_blue','hatch'),(54,'red','coupe'),(78,'white','estate'),(90,'yellow','hatch'),(107,'blue','estate')):
        car(w,x,6,67,c,'east',style,'paint')
    # Booth walls use high glass ribbon to reveal color and robot equipment.
    for a,b,z,livery in ((39,58,67,'light_blue'),(72,96,67,'white'),(100,115,67,'blue')):
        for d in (-1,1):
            zz=z+6*d
            strip(w,a,zz,b,zz,SILVER,5)
            w.box(a,6,zz,b,9,zz,'light_blue_stained_glass')
            strip(w,a,zz,b,zz,LAMP,10)
            w.box(a,11,zz,b,12,zz,PLATE)
            for x in range(a,b+1,4):
                w.box(x,6,zz,x,12,zz,CYAN)
            w.box(b,6,zz,b,12,zz,CYAN)
            for x in range(a+1,b,4):
                w.set(x,11,zz,livery+'_concrete')
        for x in (a,b):
            w.box(x,5,z-5,x,13,z-4,STEEL)
            w.box(x,5,z+4,x,13,z+5,STEEL)
            strip(w,x,z-5,x,z+5,CYAN,12)
            strip(w,x,z-5,x,z+5,DUCT,13)
            for dz in (-3,3):
                w.set(x,11,z+dz,LAMP)
                w.set(x,5,z+dz,YELLOW)
        for x in range(a+2,b,5):
            for dz in range(-5,6):
                w.set(x,13,z+dz,'waxed_oxidized_copper_grate')
            w.set(x,12,z,LAMP)
        for dz in (-6,6):
            strip(w,a,z+dz,b,z+dz,DUCT,13)
        for x in range(a+4,b,10):
            strip(w,x-1,z-1,x+1,z+1,DUCT,14)
            w.box(x,15,z,x,17,z,DUCT)
            w.set(x,16,z,DRIVE)
            for d in (-1,1):
                robot(w,x,67,d,(x+d)%5,'spray')
        if b-a>12:
            x=a+7
            w.box(x,6,z+6,x+1,8,z+6,'air')
            w.box(x-1,5,z+6,x+2,5,z+6,YELLOW)
    panel(w,115,73,['03','Lackiererei','车身涂装','Lack'],'east',CYAN)
    panel(w,54,74,['03 / A','Vorbereitung','底漆预备','Primer'],'south',CYAN)
    for x in (88,105):
        for dz in (-2,2):
            w.set(x,5,67+dz,BLUE)


def benches(w,x,z,accent=BLUE,facing='south'):
    w.box(x-2,5,z,x+2,5,z,FRAME)
    w.box(x-2,6,z,x+2,6,z,accent)
    w.box(x-2,7,z,x+2,7,z,TOP,type='bottom')
    for u in (-2,2): w.set(x+u,7,z,DRIVE)
    dir_=1 if facing=='south' else -1
    w.set(x,8,z,'black_concrete')
    w.sign(x,8,z+dir_,facing,['WKS','Check'],wood='warped',color='lime',glow=True)
    w.set(x,5,z+dir_,'polished_blackstone_stairs',facing=facing)
    w.set(x+1,8,z,'stone_button',face='floor',facing='north',powered=False)


def wheel_change(w,x,z):
    w.box(x-4,5,z-3,x+4,5,z+3,FRAME)
    for dz in (-3,3):
        strip(w,x-4,z+dz,x+4,z+dz,YELLOW,5)
    for dx in (-3,3):
        for dz in (-3,3):
            w.box(x+dx,6,z+dz,x+dx,10,z+dz,BLUE)
            w.set(x+dx,9,z+dz,DRIVE)
            w.set(x+dx,11,z+dz,LAMP)
    strip(w,x-3,z-3,x+3,z-3,CYAN,10)
    strip(w,x-3,z+3,x+3,z+3,CYAN,10)


def finish(w):
    rail(w,37,58,86,BLUE)
    rail(w,70,115,86,BLUE)
    body_transfer(w,64,86,'estate','light_gray')
    for x,c,style in ((43,'white','estate'),(54,'blue','hatch'),(77,'red','hatch'),(89,'light_blue','van'),(103,'yellow','beetle'),(111,'light_gray','coupe')):
        car(w,x,6,86,c,'east',style)
    for x in (42,76,90,104):
        for z in (81,92): benches(w,x,z,CYAN if x%3 else ORANGE,'north' if z==92 else 'south')
        if x in (76,104):
            wheel_change(w,x+1,86)
    for a,b in ((38,57),(71,114)):
        for z in (82,90):
            strip(w,a,z,b,z,STEEL,14)
            strip(w,a,z,b,z,YELLOW,15)
            for x in range(a+2,b,11):
                w.box(x,16,z,x,18,z,FRAME)
                w.set(x,13,z,LAMP)
        for x in (a,b):
            for z in (82,90): w.box(x,5,z,x,14,z,FRAME)
    for x,z in ((40,94),(49,94),(78,95),(99,95)):
        strip(w,x-2,z,x+2,z,ORANGE,5)
        for dx in (-1,1): w.box(x+dx,6,z,x+dx,7,z,TIRE)
    for x,z in ((43,90),(93,84),(108,90)):
        for d in (-1,1):
            w.box(x+d,11,z,x+d,13,z,'chain',axis='y')
            w.set(x+d,11,z,STEEL)
        strip(w,x-1,z,x+1,z,ORANGE,10)
    panel(w,116,82,['04','Endmontage','总装车间','Montage'],'east',BLUE)


def inspection(w,x,z,color,style='hatch'):
    w.box(x-4,4,z-3,x+4,4,z+3,DECK)
    for dz in (-3,3):
        for u in range(-4,5):
            w.set(x+u,4,z+dz,YELLOW if (u+dz)%2 else BLACK)
    for dz in (-2,2):
        strip(w,x-4,z+dz,x+4,z+dz,LOW,5)
    for dx in (-2,2):
        for dz in (-1,1):
            w.set(x+dx,5,z+dz,DRIVE)
    car(w,x,6,z,color,'east',style)
    for d in (-1,1):
        zz=z+3*d
        for u in (-2,2):
            w.box(x+u,6,zz,x+u,10,zz,BLUE)
            w.set(x+u,10,zz,DARK)
        strip(w,x-2,zz,x+2,zz,'white_stained_glass',8)
        for u in (-1,1):
            w.set(x+u,8,zz,LAMP)
    for dz in range(-3,4):
        w.set(x-2,11,z+dz,STEEL)
        w.set(x+2,11,z+dz,STEEL if dz%2 else LAMP)


def inspection_and_dispatch(w):
    strip(w,132,40,160,51,STEEL)
    strip(w,132,62,160,73,STEEL)
    for x in (139,153):
        for z in (40,51,62,73):
            for u in (-2,0,2):
                w.set(x+u,4,z,WHITE)
    for x,z,c,s in (
            (138,45,'lime','hatch'),(153,45,'red','coupe'),
            (138,67,'light_blue','van'),(153,67,'white','estate')):
        inspection(w,x,z,c,s)
        benches(w,x,z+5,BLUE)
        for dx in (-1,1):
            w.set(x+dx,5,z+8,STEEL)
        beacon(w,x+5,5,z)
    panel(w,131,51,['05','Qualitätslabor','质量检测','Prüfung'],'west',BLUE)
    # Final inspection mirrors a headlamp wall in the north-east cell.
    for z in (41,63):
        for x in range(173,190,4):
            w.box(x,5,z,x,9,z,FRAME)
            w.set(x,9,z,LAMP)
        strip(w,173,z,189,z,BLUE,9)
        strip(w,173,z,189,z,'light_gray_concrete',6)
        strip(w,173,z+1,189,z+1,STEEL,5)
        for x in (176,182,188):
            w.set(x,6,z+1,LAMP)
            w.set(x,7,z+1,STEEL)
    for x,z,c,s,h in (
        (178,48,'yellow','beetle','north'),(186,48,'blue','estate','north'),
        (178,69,'light_gray','hatch','north'),(186,69,'red','coupe','north'),
        (181,89,'white','van','south'),
        (137,84,'red','hatch','south'),(144,86,'blue','hatch','south'),
        (151,85,'light_blue','estate','south'),(158,87,'lime','hatch','south')):
        car(w,x,5,z,c,h,s)
        for u in (-2,2):
            strip(w,x+u,z-4,x+u,z+4,WHITE)
        strip(w,x-1,z+4,x+1,z+4,WHITE)
    panel(w,131,87,['06','Versand','车辆发运','Tor 06'],'west',BLUE)
    panel(w,172,88,['07','Lichttest','灯光标定','Prüfstand'],'west',BLUE)
    for x in (133,158,176,187):
        for zz in (79,94):
            w.set(x,5,zz,YELLOW)
            w.set(x,6,zz,BLACK)
            w.set(x,7,zz,YELLOW)
            w.set(x,8,zz,LAMP)
    for x in (140,158,177,187):
        strip(w,x-1,96,x+1,96,DARK)
        for u in (-1,1): w.set(x+u,5,96,YELLOW)


def route_guide(w):
    for z,lines in (
        (19,['WERK','Produktionsweg','生产参观线','BLAU']),
        (40,['← 02 · 01','Pressen / Rohbau','冲压 · 焊装','01 · 02']),
        (62,['← 03 · 05 →','Lack / Prüfung','涂装 · 质检','03 · 05']),
        (83,['← 04 · 06 →','Montage / Versand','总装 · 发运','04 · 06'])):
        w.box(119,5,z,119,7,z,BLUE)
        w.set(119,7,z+1,STEEL)
        w.sign(120,7,z,'east',lines,wood='warped',color='white',glow=True)
        w.sign(119,7,z-1,'north',lines,wood='warped',color='white',glow=True)
        w.set(119,8,z,LAMP)


def build_assembly(w):
    """Fit out the rolling hall. Call after shell and finished slab."""
    platforms(w)
    logistics(w)
    stamp(w)
    weld(w)
    paint(w)
    finish(w)
    inspection_and_dispatch(w)
    route_guide(w)
