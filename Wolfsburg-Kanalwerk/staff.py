"""Kanalwerk | west wing. All coordinates are absolute, y denotes a floor block."""

OAK = 'rechiseled:oak_planks_flooring'
BIRCH = 'rechiseled:birch_planks_flooring'
WALNUT = 'rechiseled:dark_oak_planks_flooring'
PINE = 'rechiseled:spruce_planks_flooring'
WHITE = 'rechiseled:quartz_block_small_tiles'
GREY = 'rechiseled:andesite_tiles'
CREAM = 'white_terracotta'
METAL = 'polished_deepslate'
PANEL = 'stripped_spruce_log'
SEA = 'dark_prismarine'
LIGHT = 'sea_lantern'
MINT = 'waxed_oxidized_cut_copper'
Y = 'yuushya:'
VEGETATION = ('potted_fern', 'potted_azalea_bush', 'potted_bamboo',
              'potted_orange_tulip', 'potted_cornflower', 'potted_flowering_azalea_bush')


def label(w, x, y, z, facing, *lines):
    w.sign(x, y, z, facing, list(lines), wood='dark_oak', color='white', glow=True)


def pendant(w, x, y, z, drop=2):
    if drop > 1:
        w.box(x, y+8-drop, z, x, y+6, z, 'chain', axis='y')
    w.set(x, y+7-drop, z, 'lantern', hanging=True)


def plant(w, x, y, z, tall=2):
    w.set(x, y+1, z, 'terracotta' if (x+z)%3 else 'flower_pot' if tall == 0 else 'mud_bricks')
    if tall:
        w.box(x, y+2, z, x, y+tall+1, z,
              ('azalea_leaves','oak_leaves','flowering_azalea_leaves')[(x+z)%3], persistent=True)


def pot(w, x, y, z):
    w.set(x, y, z, VEGETATION[(x*7+z)%len(VEGETATION)])


def door(w, x, y, z, facing, wood='birch', hinge='left'):
    for i, half in enumerate(('lower','upper')):
        w.set(x, y+1+i, z, wood+'_door', facing=facing, half=half, hinge=hinge, open=False, powered=False)


def room(w, x1, z1, x2, z2, y, wall, entry, width=3, double=False):
    """Screen a room with a three-block high passage and a clerestory."""
    for z in (z1,z2):
        w.box(x1,y+1,z,x2,y+5,z,wall)
        w.box(x1+1,y+3,z,x2-1,y+4,z,'light_gray_stained_glass')
    for x in (x1,x2):
        w.box(x,y+1,z1,x,y+5,z2,wall)
        w.box(x,y+3,z1+2,x,y+4,z2-2,'light_gray_stained_glass')
    for z in ([z1,z2] if double else [z2 if entry[0]=='south' else z1]):
        left=entry[1]
        w.box(left,y+1,z,left+width-1,y+3,z,'air')
        w.box(left-1,y+1,z,left-1,y+5,z,PANEL)
        w.box(left+width,y+1,z,left+width,y+5,z,PANEL)
        w.box(left,y+4,z,left+width-1,y+4,z,'ochre_froglight',axis='x')


def table(w, x1, x2, y, z, wood='spruce', chairs='mangrove'):
    """Lunch tables with chairs on both sides and sparse place settings."""
    for x in range(x1, x2+1):
        w.set(x, y+1, z, wood+'_slab', type='top')
        if x in (x1, x2):
            w.set(x, y+1, z, Y+'raw_oak_table', facing='north')
        if (x-x1) % 2 == 0:
            chair='chair_orange_concrete' if chairs=='acacia' else 'chair_red_concrete' if chairs=='mangrove' else 'chair_cyan_concrete'
            w.set(x, y+1, z-1, Y+chair, facing='south')
            w.set(x, y+1, z+1, Y+chair, facing='north')
            if (x+z)%3:
                w.set(x, y+2, z, 'heavy_weighted_pressure_plate')
        elif x == x1+1:
            pot(w, x, y+2, z)
        elif x == x2-1:
            w.set(x, y+2, z, 'white_candle', candles=2, lit=True)
    pendant(w, (x1+x2)//2, y, z, 3)


def settee(w, x1, x2, y, z, back, wood='warped'):
    facing='south' if back=='north' else 'north'
    color={'warped':'blue','mangrove':'purple','jungle':'green','spruce':'gray','acacia':'orange'}[wood]
    for x in range(x1,x2+1):
        p='middle' if x1<x<x2 else 'left' if (x==x1)==(facing=='north') else 'right'
        w.set(x,y+1,z,Y+'couch_'+color+'_wool',facing=facing,pos=p,shape='straight')
    for x in (x1-1, x2+1):
        w.set(x, y+1, z, 'smooth_sandstone_slab')


def lounge(w, x, y, z, wood='warped', carpet='yellow'):
    """Soft seating centered at x,z. 9 by 7 bay."""
    w.box(x-3, y+1, z-2, x+3, y+1, z+2, carpet+'_carpet')
    w.box(x-2, y+1, z-1, x+2, y+1, z+1, 'white_carpet')
    settee(w, x-2, x+2, y, z-2, 'north', wood)
    settee(w, x-2, x+2, y, z+2, 'south', wood)
    w.box(x-1, y+1, z, x+1, y+1, z, 'dark_oak_slab', type='top')
    pot(w, x-1, y+2, z)
    w.set(x+1,y+2,z,'light_gray_candle', candles=3, lit=True)
    pendant(w, x, y, z, 3)


def circulation(w):
    # Continuous inlaid stone promenades across the facade and between wings.
    for y, floor in ((4,OAK),(11,PINE),(18,BIRCH)):
        w.box(25,y,105,110,y,144,floor)
        w.box(25,y,123,110,y,129,GREY)
        w.box(25,y,125,110,y,127,'smooth_stone')
        for z in (124,128):
            w.box(25,y,z,110,y,z,SEA)
        for x in range(27,111,8):
            for z in (124,128):
                w.set(x,y,z,LIGHT)
            w.box(x,y+6,124,x,y+6,128,'stripped_dark_oak_log',axis='z')
            w.box(x,y+6,125,x,y+6,127,'ochre_froglight',axis='z')
        for x in range(25,111):
            for z in (123,129):
                w.set(x,y+6,z,'spruce_slab',type='top')
        if y < 18:
            w.box(61,y,105,68,y,144,GREY)
            w.box(63,y,105,66,y,144,'smooth_stone')
            for x in (62,67):
                w.box(x,y,105,x,y,144,SEA)
                for z in (107,115,123,129,135,142):
                    w.set(x,y,z,LIGHT)
                    if z not in (123,129):
                        w.box(63,y+6,z,66,y+6,z,'ochre_froglight',axis='x')
            # Paired structural piers mark the north/south axis.
            for x in (60,69):
                for z in (108,121,131,142):
                    w.box(x,y+1,z,x,y+6,z,PANEL)
                    w.set(x,y+1,z,METAL)
                    w.set(x,y+5,z,'ochre_froglight')
                    w.box(x-1,y+6,z,x+1,y+6,z,PANEL,axis='x')
    # Round-trip orientation boards inside the long corridor.
    for y in (4,11,18):
        for x in (35,58,87,106):
            w.box(x-2,y+5,126,x+2,y+5,126,SEA)
            for xx in (x-2,x+2):
                w.set(xx,y+6,126,'chain')
            w.set(x,y+5,126,'ochre_froglight')
            label(w,x+3,y+5,126,'east','← West', {4:'餐厅',11:'休息室',18:'宿舍'}[y])
            label(w,x-3,y+5,126,'west','Ost →','展览厅')


def stairwell(w, x, z, step, name):
    """Nine-block-wide return stair, two 4+3 flights. The front faces the corridor."""
    a = 'south' if step == 1 else 'north'
    b = 'north' if step == 1 else 'south'
    def t(i):
        return z+step*i
    for y in (4,11,18):
        for side in (x,x+8):
            w.box(side,y+1,t(0),side,y+6,t(7),CREAM)
            w.box(side,y+1,t(0),side,y+6,t(0),PANEL)
            w.box(side,y+2,t(2),side,y+5,t(5),'light_gray_stained_glass')
            w.set(side,y+4,t(0),'ochre_froglight')
        w.box(x,y+1,t(7),x+8,y+6,t(7),SEA)
        w.box(x+2,y+2,t(7),x+6,y+5,t(7),MINT)
        w.box(x+4,y+1,t(0),x+4,y+6,t(3),PANEL)
        w.box(x+4,y+2,t(1),x+4,y+4,t(3),'tinted_glass')
        if y == 18:
            w.box(x+1,y+6,t(5),x+7,y+6,t(5),'ochre_froglight',axis='x')
        for xx in (x+1,x+7):
            w.set(xx,y+5,t(7),LIGHT)
        label(w,x+4,y+2,t(-1),b,name,'EG  食堂','1  休息室','2  宿舍')
    for y in (4,11):
        w.box(x+1,y+7,t(1),x+7,y+7,t(6),'air')
        w.box(x+4,y+7,t(1),x+4,y+7,t(3),PANEL)
        # Flight one, ascending away from the promenade.
        for i in range(4):
            if i:
                w.box(x+1,y+1,t(i),x+3,y+i,t(i),WALNUT)
            w.box(x+1,y+i+1,t(i),x+3,y+i+1,t(i),'smooth_quartz_stairs',facing=a)
        w.box(x+1,y+4,t(4),x+7,y+4,t(6),PINE)
        # Flight two returns to the promenade.
        for i in range(3):
            w.box(x+5,y+4+i,t(3-i),x+7,y+4+i,t(3-i),WALNUT)
            w.box(x+5,y+5+i,t(3-i),x+7,y+5+i,t(3-i),'smooth_quartz_stairs',facing=b)
        # Landing and stair lights are flush with the wall, never in the head space.
        for i in range(4):
            w.set(x,y+2+i,t(i),LIGHT)
            w.set(x+8,y+7-i,t(i),LIGHT)
        w.set(x+4,y+5,t(7),LIGHT)
    w.box(x+1,19,t(0),x+3,19,t(0),'light_gray_stained_glass')
    w.box(x+5,5,t(0),x+7,5,t(0),'spruce_planks')
    w.box(x+5,6,t(0),x+7,6,t(0),'flowering_azalea_leaves',persistent=True)
    w.box(x+1,5,t(4),x+7,7,t(6),WALNUT)
    w.box(x+5,5,t(1),x+7,7,t(3),WALNUT)


def apartment(w, x, xmax, z, step, number):
    """The canal and works bedrooms mirror one another around the main promenade."""
    y = 18
    inward = 'south' if step == 1 else 'north'
    outward = 'north' if step == 1 else 'south'
    rear = 14 if step == 1 else 17
    def t(i):
        return z+step*i
    hue,accent,wood = (
        ('blue','blue_terracotta','dark_prismarine'),
        ('orange','terracotta','acacia'),
        ('cyan','cyan_terracotta','warped'),
        ('green','green_terracotta','spruce'),
        ('red','red_terracotta','mangrove'),
        ('light_blue','light_blue_terracotta','birch')
    )[(number-1)%6]
    single = number in (1,3,5,8,10,12)
    # Plastered partitions, timber reveals and a clerestory over the door.
    w.box(x,y+1,t(0),x,y+6,t(rear),CREAM)
    w.box(x,y+1,t(0),xmax,y+6,t(0),CREAM)
    w.box(x,y+1,t(0),x,y+6,t(0),PANEL)
    w.box(x+6,y+1,t(0),x+8,y+5,t(0),PANEL)
    w.box(x+7,y+3,t(0),x+7,y+4,t(0),'light_gray_stained_glass')
    door(w,x+7,y,t(0),outward,'spruce')
    label(w,x+6,y+2,t(-1),outward,'WEST · %03d'%(200+number),
          'Einzel' if single else 'Doppel','单人间' if single else '双人间')
    w.box(x+1,y+1,t(0),x+4,y+1,t(0),PINE)
    w.box(x+1,y+2,t(0),x+4,y+4,t(0),accent)
    w.box(x+2,y+3,t(0),x+3,y+3,t(0),'ochre_froglight',axis='x')
    w.box(x+1,y+6,t(1),xmax,y+6,t(rear),'smooth_quartz')
    w.box(x+6,y+1,t(1),x+8,y+1,t(4),hue+'_carpet')
    w.box(x+7,y+6,t(1),x+7,y+6,t(5),LIGHT)
    # Bathroom with tiled wet area and shower, sink and WC.
    w.box(x+1,y,t(1),x+4,y,t(5),WHITE)
    w.box(x+5,y+1,t(1),x+5,y+5,t(6),WHITE)
    w.box(x+1,y+1,t(6),x+4,y+5,t(6),WHITE)
    w.box(x+1,y+5,t(1),x+4,y+5,t(5),CREAM)
    w.box(x+2,y+5,t(2),x+3,y+5,t(4),LIGHT)
    door(w,x+5,y,t(3),'east')
    w.box(x+5,y+3,t(2),x+5,y+4,t(4),'white_stained_glass')
    w.set(x+1,y+1,t(1),Y+'toilet',facing=inward)
    w.set(x+3,y+1,t(1),Y+'sink',facing=inward)
    w.box(x+3,y+3,t(1),x+4,y+4,t(1),'light_blue_stained_glass')
    w.box(x+1,y,t(4),x+2,y,t(5),GREY)
    w.box(x+3,y+1,t(4),x+3,y+3,t(5),'light_blue_stained_glass')
    w.box(x+1,y+1,t(3),x+1,y+3,t(3),'light_blue_stained_glass')
    w.set(x+1,y+4,t(5),'end_rod',facing='down')
    w.set(x+1,y+2,t(5),'stone_button',face='wall',facing=outward)
    w.box(xmax,y+1,t(1),xmax,y+3,t(4),PANEL)
    w.box(xmax,y+1,t(1),xmax,y+2,t(3),'barrel',facing='west')
    w.box(xmax,y+3,t(1),xmax,y+3,t(4),'spruce_slab')
    # The bathroom back forms a timber headboard with independent working beds.
    w.box(x+1,y+1,t(6),x+4,y+3,t(6),PANEL)
    w.box(x+1,y+3,t(6),x+4,y+3,t(6),accent)
    for u in ((1,) if single else (1,3)):
        w.set(x+u,y+1,t(7),hue+'_bed',facing=outward,part='head',occupied=False)
        w.set(x+u,y+1,t(8),hue+'_bed',facing=outward,part='foot',occupied=False)
    w.set(x+2,y+1,t(7),'barrel',facing=inward)
    w.set(x+2,y+2,t(7),'lantern',hanging=False)
    if single:
        w.set(x+3,y+1,t(7),'bookshelf')
        pot(w,x+3,y+2,t(7))
    w.box(x+1,y+1,t(9),x+4,y+1,t(10),'light_gray_carpet')
    w.box(x+1,y+1,t(9),x+3,y+1,t(9),hue+'_carpet')
    # Window desk, task lamp, and a small sectional with a coffee table.
    v = rear-1
    w.box(x+4,y+1,t(v),x+8,y+1,t(v),'spruce_slab',type='top')
    w.set(x+4,y+1,t(v),'bookshelf')
    w.set(x+4,y+2,t(v),Y+'desk_lamp_0',facing=outward)
    w.set(x+6,y+2,t(v),Y+'laptop',facing=outward,form=0)
    w.set(x+6,y+1,t(v-1),Y+'office_chair_black_wool',facing=inward)
    w.set(x+8,y+1,t(v),'barrel',facing=outward)
    pot(w,x+8,y+2,t(v))
    w.box(xmax-4,y+1,t(7),xmax-1,y+1,t(10),'white_carpet')
    w.box(xmax,y+1,t(7),xmax,y+1,t(10),wood+'_stairs',facing='east')
    w.box(xmax-2,y+1,t(8),xmax-2,y+1,t(9),'oak_slab',type='top')
    pot(w,xmax-2,y+2,t(9))
    w.box(xmax,y+1,t(5),xmax,y+3,t(5),'bookshelf')
    w.box(xmax,y+1,t(6),xmax,y+3,t(6),PANEL)
    w.set(xmax,y+2,t(6),'ochre_froglight')
    plant(w,xmax,y,t(rear-1))
    if rear > 14:
        # North units include breakfast nooks on the garden side.
        w.box(x+1,y+1,t(12),x+1,y+1,t(16),PINE)
        w.set(x+1,y+1,t(13),'water_cauldron',level=2)
        w.set(x+1,y+2,t(13),'tripwire_hook',facing='east')
        w.set(x+1,y+1,t(15),'furnace',facing='east')
        w.set(x+1,y+2,t(15),'heavy_weighted_pressure_plate')
        pot(w,x+1,y+2,t(16))
        w.box(x+1,y+4,t(12),x+1,y+4,t(16),'barrel',facing='east')
        w.box(x+1,y+3,t(13),x+1,y+3,t(15),'birch_slab',type='top')
    else:
        plant(w,x+1,y,t(rear-1),3)
        w.box(x+2,y+1,t(rear-1),x+2,y+2,t(rear-1),'bookshelf')
    for i in (6,11,rear):
        w.box(x+1,y+6,t(i),xmax,y+6,t(i),PANEL,axis='x')
        w.box(x+4,y+6,t(i),x+7,y+6,t(i),'ochre_froglight',axis='x')
    pendant(w,xmax-2,y,t(8),3)
    pendant(w,x+2,y,t(10),2)


def residential(w):
    for i, (x,xmax) in enumerate(((25,35),(36,46),(47,57),(58,68),(82,95),(96,110))):
        apartment(w,x,xmax,122,-1,i+1)
    for i, (x,xmax) in enumerate(((25,36),(50,61),(62,73),(74,85),(86,97),(98,110))):
        apartment(w,x,xmax,130,1,i+7)
    y = 18
    # Laundry and linen room behind the north stair.
    w.box(69,y+1,105,69,y+6,122,CREAM)
    w.box(69,y,105,81,y,113,WHITE)
    for x in range(74,81,2):
        w.box(x,y+1,113,x+1,y+3,113,'iron_block')
        w.set(x,y+1,113,Y+'washing_machine',facing='north')
        w.set(x,y+2,113,Y+'washing_machine',facing='north')
        w.set(x+1,y+1,113,Y+'sink',facing='north')
        w.set(x+1,y+2,113,Y+'washing_machine_sym',facing='north')
        w.set(x,y+4,113,'barrel',facing='north')
    w.box(70,y+1,106,70,y+3,110,'barrel',facing='east')
    w.box(74,y+1,109,78,y+1,109,'smooth_quartz_slab',type='top')
    w.box(74,y+2,109,75,y+2,109,'white_carpet')
    w.set(78,y+2,109,'cyan_carpet')
    plant(w,81,y,106)
    for x in (72,76,80):
        w.box(x,y+6,106,x,y+6,112,LIGHT)
    for z in (114,120):
        pendant(w,71,y,z)
    label(w,69,y+2,123,'south','Wäscherei','洗衣间')
    # Resident tea room on the canal side.
    w.box(49,y+1,130,49,y+6,144,CREAM)
    w.box(37,y,139,48,y,144,PINE)
    w.box(37,y+1,139,37,y+5,144,CREAM)
    w.box(38,y+1,139,44,y+1,139,'smooth_quartz')
    w.set(38,y+1,139,'furnace',facing='south')
    w.set(38,y+2,139,'smoker',facing='south')
    w.set(39,y+2,139,Y+'coffee_machine',facing='south')
    w.set(41,y+1,139,'water_cauldron',level=3)
    w.set(41,y+2,139,'tripwire_hook',facing='south')
    w.set(42,y+2,139,'cake',bites=2)
    pot(w,44,y+2,139)
    w.box(38,y+4,139,44,y+4,139,'barrel',facing='south')
    table(w,39,43,y,142,'birch','warped')
    plant(w,47,y,143)
    for z in (132,137,142):
        pendant(w,47,y,z)
    w.box(39,y+6,140,44,y+6,140,LIGHT)
    label(w,49,y+2,129,'north','Teeküche','茶水间')


def cafeteria(w):
    y = 4
    # North production door, warm vestibule, and coat lockers.
    for x in range(52,60,2):
        w.set(x,y+1,106,'barrel',facing='south')
        w.set(x,y+2,106,'barrel',facing='south')
        w.set(x,y+3,106,'iron_trapdoor',facing='south',half='top',open=False)
    w.box(51,y+4,106,59,y+5,106,PANEL)
    label(w,55,y+4,107,'south','Produktion','生产车间')
    # South canal entrance with an all-weather shoe and cycle rack.
    w.box(51,y+4,142,59,y+5,142,PANEL)
    for x in (52,55,58):
        w.set(x,y+1,142,'barrel',facing='north')
        w.set(x,y+2,142,'barrel',facing='north')
        w.set(x,y+3,142,'chain')
        w.set(x,y+4,142,'lantern')
    label(w,56,y+4,141,'north','Kanalterrasse','运河入口')
    # Back-of-house kitchen in the west bay.
    room(w,26,105,45,121,y,CREAM,('south',38))
    w.box(27,y,106,44,y,120,WHITE)
    w.box(26,y+1,106,45,y+1,106,'smooth_quartz')
    # Prep islands, ovens, fridge wall and service pass.
    for z in (108,113,118):
        w.box(27,y+1,z,43,y+1,z,'quartz_slab',type='top')
        w.box(27,y+2,z,43,y+2,z,'iron_block')
        for x in (29,35,41):
            w.set(x,y+2,z,Y+'sink',facing='south')
        w.box(27,y+3,z,43,y+3,z,'iron_trapdoor',facing='south',half='top')
    for x,b in ((28,'furnace'),(30,'smoker'),(32,'blast_furnace'),(34,'furnace'),(36,'smoker'),(38,'barrel'),(40,'barrel')):
        w.set(x,y+1,106,b,facing='south')
        w.set(x,y+2,106,'iron_trapdoor',facing='south',half='top',open=False)
    for z in (107,115,120):
        w.box(44,y+1,z,44,y+4,z,'bookshelf')
        w.set(44,y+5,z,'lantern')
    w.box(44,y+1,108,44,y+3,113,'glass_pane')
    w.box(45,y+3,107,45,y+3,120,'air')
    w.box(45,y+2,107,45,y+2,120,'air')
    # Open service pass faces east. Trays and espresso sit on the pass.
    for z in range(107,121):
        w.set(45,y+2,z,'quartz_slab',type='top')
        if z % 2:
            w.set(45,y+3,z,'cake',bites=(z%3))
        else:
            w.set(45,y+3,z,'lantern')
    w.box(45,y+4,107,45,y+4,120,'white_stained_glass')
    w.box(45,y+5,107,45,y+5,120,PANEL,axis='z')
    label(w,46,y+5,114,'east','Küche','厨房')
    # Main dining hall has a social spine and three distinct table families.
    room(w,84,105,109,121,y,CREAM,('south',91),width=4)
    for x in range(85,110,4):
        w.box(x,y+1,105,x,y+5,105,'light_gray_stained_glass')
        if x not in range(90,96):
            w.box(x,y+1,121,x,y+5,121,'light_gray_stained_glass')
        w.box(x,y+6,105,x,y+6,121,PANEL)
    for z in (108,114,119):
        table(w,87,96,y,z,'spruce','acacia')
        table(w,99,107,y,z,'birch','mangrove')
    # A quiet window bar with seats for solo lunches.
    w.box(85,y+1,107,85,y+4,119,'bookshelf')
    w.box(86,y+1,107,108,y+1,107,'smooth_quartz_slab',type='top')
    for x in range(87,109,3):
        w.set(x,y+1,108,Y+'bar_stool_raw_dark_oak_wood',facing='north')
        w.set(x,y+2,107,'lantern')
    w.box(94,y+5,106,98,y+5,106,PANEL,axis='x')
    label(w,96,y+5,107,'south','Mensa am Kanal','员工餐厅')
    # Dessert counter and coffee roastery at the east end.
    w.box(98,y+1,122,109,y+1,122,'dark_oak_slab',type='top')
    for x,b in ((99,'barrel'),(101,'smoker'),(103,'barrel'),(105,'furnace'),(107,'barrel')):
        w.set(x,y+1,122,b,facing='south')
        w.set(x,y+2,122,'iron_trapdoor',facing='south',half='top',open=False)
    w.set(100,y+2,122,'cake',bites=1)
    w.set(104,y+2,122,Y+'coffee_machine',facing='south')
    w.set(108,y+2,122,Y+'microwaver',facing='south')
    w.box(98,y+3,122,109,y+3,122,'white_stained_glass')
    label(w,103,y+4,122,'south','Kaffee · Kuchen','咖啡 · 烘焙')
    # Return/recycling island and wash-up pass.
    w.box(84,y+1,132,109,y+1,132,'smooth_quartz_slab',type='top')
    for x,b in ((85,'composter'),(87,'composter'),(89,'cauldron'),(91,'water_cauldron'),(93,'barrel'),(95,'barrel'),(97,'composter')):
        if b == 'water_cauldron':
            w.set(x,y+1,132,b,level=3)
        elif b == 'barrel':
            w.set(x,y+1,132,b,facing='north')
        else:
            w.set(x,y+1,132,b)
    w.box(84,y+2,132,109,y+2,132,'iron_trapdoor',facing='south',half='top',open=False)
    w.box(84,y+4,132,109,y+4,132,'spruce_slab',type='top')
    label(w,105,y+4,131,'north','Rückgabe','回收')
    # Canal-facing tables and soft seating for shorter pauses.
    for xlo,xhi in ((26,33),(51,58),(71,79),(83,93),(96,107)):
        for z in (136,141):
            if xlo == 51 and z == 141:
                table(w,xlo,xhi,y,139,'birch','acacia')
            else:
                table(w,xlo,xhi,y,z,'birch','acacia')
    # Green wall and plant islands improve sight lines without blocking them.
    for x,z in ((48,107),(48,119),(80,110),(80,117),(82,127),(104,127)):
        plant(w,x,y,z,3)
    w.box(47,y+1,108,47,y+4,116,'moss_block')
    for z in range(109,117,2):
        w.set(47,y+3,z,'flowering_azalea_leaves',persistent=True)
    for x in (48,82,105):
        w.box(x,y+6,107,x,y+6,121,LIGHT)
    for z in (109,114,119):
        pendant(w,81,y,z,3)
    w.set(80,y+5,126,SEA)
    label(w,81,y+5,126,'east','Mensa · Hof','餐厅庭院')


def refresh(w):
    y = 11
    # Small screening, reception and lockers flank the main stair.
    room(w,26,105,46,122,y,CREAM,('south',35),width=4)
    w.box(26,y+1,105,46,y+4,105,'bookshelf')
    for x in (28,31,34,37,40,43):
        w.set(x,y+5,105,'lantern')
    label(w,36,y+5,106,'south','Ruheraum','休息室')
    w.box(27,y+1,108,44,y+1,108,'smooth_quartz_slab',type='top')
    for x in (28,32,36,40):
        w.set(x,y+1,109,'spruce_stairs',facing='south')
        w.set(x,y+2,108,'lantern')
    w.box(27,y,112,44,y,118,'jungle_planks')
    for x in (29,33,37,41):
        w.set(x,y+1,112,'barrel',facing='south')
        w.set(x,y+2,112,'bookshelf')
    lounge(w,35,y,118,'jungle','orange')
    # Media lounge with low platforms, two screen walls and plants.
    lounge(w,52,y,110,'warped','cyan')
    w.box(48,y+2,105,60,y+4,105,'black_concrete')
    w.box(50,y+3,105,58,y+5,105,'light_gray_stained_glass')
    label(w,54,y+5,106,'south','Kino · Media','媒体室')
    lounge(w,52,y,119,'mangrove','purple')
    w.box(48,y+2,123,60,y+4,123,'black_concrete')
    w.box(50,y+3,123,58,y+5,123,'light_gray_stained_glass')
    label(w,54,y+5,122,'north','Spiele','游戏区')
    # Gentle rain room with a shallow indoor water garden.
    w.box(71,y,105,81,y,113,SEA)
    w.box(72,y+1,106,80,y+1,112,SEA)
    w.box(73,y+1,107,79,y+1,111,'water',level=0)
    for xx in (73,79):
        w.box(xx,y+1,107,xx,y+1,111,'smooth_quartz')
    w.box(73,y+1,107,79,y+1,107,'smooth_quartz')
    w.box(73,y+1,111,79,y+1,111,'smooth_quartz')
    w.box(74,y,108,78,y,110,SEA)
    for x in range(72,81,2):
        if 74 <= x <= 78:
            w.set(x,y+2,108,'lily_pad')
            w.set(x,y+1,110,'seagrass')
    for x in (74,78):
        w.set(x,y+1,109,LIGHT)
    w.box(72,y+1,105,80,y+1,105,'smooth_quartz_slab',type='top')
    for x in (73,76,79):
        plant(w,x,y+2,105,3)
        w.set(x,y+5,105,'lantern')
    w.set(75,y+5,105,PANEL)
    label(w,75,y+5,106,'south','Wasser · Licht','水光花园')
    # Fitness and shower wing.
    room(w,88,105,109,121,y,CREAM,('south',98),width=4)
    w.box(88,y+1,105,109,y+1,105,'dark_oak_slab',type='top')
    for x,z in ((91,109),(97,109),(103,109),(91,115),(97,115),(103,115)):
        w.set(x,y+1,z,'smooth_stone')
        w.set(x,y+2,z,'iron_bars')
        w.set(x,y+3,z,'chain')
        w.set(x,y+4,z,'iron_block')
    for z in (112,118):
        w.box(89,y+1,z,108,y+1,z,'gray_carpet')
        for x in (90,95,100,105):
            w.set(x,y+1,z,'polished_blackstone_stairs',facing='north')
            w.set(x,y+2,z,'heavy_weighted_pressure_plate')
    label(w,98,y+5,106,'south','Fitness','健身房')
    room(w,88,130,109,136,y,SEA,('north',98),width=3)
    w.box(89,y,131,108,y,135,WHITE)
    for x in (91,94,97,103,106):
        w.box(x,y+1,133,x,y+4,135,'light_blue_stained_glass')
        w.set(x+1,y+1,135,'water_cauldron',level=3)
        w.set(x+1,y+4,135,'end_rod',facing='down')
    label(w,99,y+4,129,'north','Duschen','淋浴')
    # Pantry and swap library in the east return.
    room(w,88,137,109,144,y,CREAM,('north',90),width=3)
    w.box(88,y+1,140,88,y+3,142,'air')
    w.box(88,y+4,140,88,y+4,142,'ochre_froglight',axis='x')
    for x in range(90,109,3):
        w.set(x,y+1,143,'barrel',facing='north')
        w.set(x,y+2,143,'barrel',facing='north')
        w.set(x,y+3,143,'lantern')
    w.box(93,y+1,140,106,y+1,140,'birch_slab',type='top')
    for x in range(91,108,3):
        w.set(x,y+1,141,'bookshelf')
        w.set(x,y+2,141,'lectern',facing='north')
    label(w,87,y+4,141,'west','Bibliothek','交换图书角')
    for x,z,ch,mat in ((30,136,'blue','warped'),(53,135,'light_gray','spruce'),
                      (54,141,'lime','jungle'),(75,136,'orange','acacia'),
                      (75,142,'purple','mangrove')):
        lounge(w,x,y,z,mat,ch)
    for x,z in ((27,126),(47,127),(69,117),(82,135),(106,139)):
        plant(w,x,y,z,3)
    for x in (28,54,76,99):
        w.box(x,y+6,107,x,y+6,113 if x==76 else 120,LIGHT)
    for z in (112,119,134,141):
        pendant(w,83,y,z,3)


def build(w):
    circulation(w)
    stairwell(w,73,122,-1,'Nordtreppe')
    stairwell(w,37,130,1,'Südtreppe')
    cafeteria(w)
    refresh(w)
    residential(w)
