"""The boathouse, a fictional employee lodge. All coordinates use the site origin."""

R = 'rechiseled:'
Y = 'yuushya:'
LIME = 'smooth_sandstone'
MILK = 'smooth_quartz'
SHALE = 'polished_deepslate'
WALL = 'white_terracotta'
FRAME = 'stripped_dark_oak_log'
BEAM = 'stripped_spruce_log'
BLUE = 'dark_prismarine'
BRONZE = 'waxed_cut_copper'
GLOW = 'ochre_froglight'
WHITE = 'sea_lantern'
GLASS = 'light_gray_stained_glass'
PINE = R+'spruce_planks_flooring'
DECK = R+'oak_planks_woven'
OAK = R+'oak_planks_flooring'
MAPLE = R+'birch_planks_mosaic'
TILE = R+'quartz_block_small_tiles'
STONE = R+'andesite_tiles'
BLACK = R+'netherite_block_small_tiles'
STEEL = R+'iron_block_sheets'
OPP = {'south':'north','north':'south','east':'west','west':'east'}


def mark(w,x,y,z,face,*lines):
    w.sign(x,y,z,face,list(lines),wood='dark_oak',color='white',glow=True)


def model(w,x,y,z,block,face='south',**state):
    w.set(x,y,z,Y+block,facing=face,**state)


def light(w,x,y,z):
    w.box(x,y+5,z,x,y+6,z,'chain')
    w.set(x,y+4,z,'lantern',hanging=True)


def planter(w,x,y,z):
    w.set(x,y+1,z,'terracotta')
    w.set(x,y+2,z,'azalea_leaves',persistent=True)
    w.set(x,y+3,z,'flowering_azalea_leaves',persistent=True)


def bench(w,x,y,z,side,length=3,material='spruce'):
    for k in range(length):
        pos='middle' if 0<k<length-1 else 'left' if (k==0)==(side=='north') else 'right'
        model(w,x+k,y+1,z,'bench_raw_'+material+'_wood',side,pos=pos)


def lounge(w,x,y,z,tone):
    w.box(x-3,y+1,z-2,x+3,y+1,z+2,tone+'_carpet')
    w.box(x-2,y+1,z-1,x+2,y+1,z+1,'white_carpet')
    for dx in (-2,0,2):
        for dz,f in ((-2,'south'),(2,'north')):
            model(w,x+dx,y+1,z+dz,'cushion_armchair_'+tone+'_wool',f)
    w.box(x-1,y+1,z,x+1,y+1,z,'dark_oak_slab',type='top')
    model(w,x-1,y+2,z,'books',form=1)
    w.set(x,y+2,z,'potted_cornflower')
    model(w,x+1,y+2,z,'small_coffee','north')
    light(w,x,y,z)


def arrow(w,y,z,line):
    w.box(35,y+4,z,39,y+4,z,BLUE)
    w.box(36,y+4,z,38,y+4,z,GLOW,axis='x')
    for x in (35,39):
        w.box(x,y+5,z,x,y+6,z,'chain')
    mark(w,37,y+4,z+1,'south',*line)
    mark(w,37,y+4,z-1,'north',*line)


def levels(w):
    for y,finish in ((5,STONE),(12,DECK),(19,OAK)):
        w.box(13,y,71,61,y,138,finish)
        w.box(33,y,71,41,y,138,PINE)
        w.box(35,y,71,39,y,138,LIME)
        for x in (34,40):
            w.box(x,y,71,x,y,138,BLUE)
            for z in range(73,138,5):
                w.set(x,y,z,GLOW if z%2 else BRONZE)
        for z in (73,80,87,95,102,109,117,124,131,137):
            w.box(34,y+6,z,40,y+6,z,FRAME,axis='x')
            w.box(36,y+6,z,38,y+6,z,GLOW,axis='x')
        for z in (90,115):
            for x in range(15,62,6):
                if x not in (33,39):
                    w.box(x,y+6,z,x+2 if x<60 else x,y+6,z,GLOW,axis='x')
        for z in (75,83,120,126,134):
            for x in (16,24,46,54):
                w.box(x-1,y+6,z,x+4,y+6,z,'stripped_birch_log',axis='x')
                w.box(x,y+6,z,x+3,y+6,z,GLOW,axis='x')
        # Continuous slender columns tie the two window galleries to the central bridge.
        for x in (22,32,42,52):
            for z in (97,113):
                w.box(x,y+1,z,x,y+6,z,FRAME)
                w.set(x,y+1,z,SHALE)
                w.set(x,y+5,z,BRONZE)
                w.set(x,y+4,z,GLOW)
        for z in (92,116):
            arrow(w,y,z,{5:('工坊  ·  前台','2F  湖景餐厅','3F  员工宿舍'),
                         12:('湖景餐厅','花园咖啡','员工休息室'),
                         19:('宿舍  ·  静区','淋浴与盥洗','临窗阅读区')}[y])
    w.box(41,5,90,61,5,96,STONE)
    w.box(41,5,91,61,5,95,LIME)
    for x in range(43,62,4):
        for z in (90,96):
            w.set(x,5,z,WHITE)


def stair(w,x,z,d):
    """Three-block-wide flights, framed in oak and ribbed glass."""
    side='south' if d==1 else 'north'
    end=z+6*d
    def t(k):
        return z+k*d
    for y in (5,12,19):
        for dx in (-1,3):
            w.box(x+dx,y+1,z,x+dx,y+6,end,GLASS)
            for zz in (z,end):
                w.box(x+dx,y+1,zz,x+dx,y+6,zz,BEAM)
                w.set(x+dx,y+4,zz,WHITE)
            for i in (1,3,5):
                w.set(x+dx,y+1+i,t(i),WHITE)
        w.box(x,y+6,t(-2),x+2,y+6,t(-2),GLOW,axis='x')
        w.box(x,y+6,t(8),x+2,y+6,t(8),GLOW,axis='x')
        mark(w,x-1,y+2,t(-1),OPP[side],'湖畔楼', '1F  接待与工坊','2F  餐厅','3F  宿舍')
        mark(w,x+3,y+2,t(7),side,'湖畔楼','1F  接待与工坊','2F  餐厅','3F  宿舍')
    for y in (5,12):
        w.box(x,y+7,z,x+2,y+7,end,'air')
        for i in range(7):
            w.box(x,y+1+i,t(i),x+2,y+1+i,t(i),'smooth_quartz_stairs',facing=side)
            if i:
                w.box(x,y+i,t(i),x+2,y+i,t(i),PINE)
            if y==5 and i>=2:
                w.box(x,y+1,t(i),x+2,y+i-1,t(i),PINE)
    w.box(x,12,z,x+2,12,z,PINE)
    w.box(x,19,z,x+2,19,z,PINE)
    w.box(x,20,z,x+2,20,z,'light_blue_stained_glass')
    w.box(x,25,z,x+2,25,end,'stripped_birch_log',axis='z')
    w.box(x+1,25,t(1),x+1,25,t(5),GLOW,axis='z')


def atrium(w,x,species):
    """A grove seen down through two gallery openings and an elliptical chandelier."""
    for y in (12,19):
        w.box(x-4,y,98,x+4,y,112,'air')
        for dx in (-5,5):
            w.box(x+dx,y+1,98,x+dx,y+1,112,'light_blue_stained_glass')
        for z in (97,113):
            w.box(x-4,y+1,z,x+4,y+1,z,'light_blue_stained_glass')
            w.box(x-3,y+6,z,x+3,y+6,z,BEAM,axis='x')
            w.box(x-2,y+6,z,x+2,y+6,z,GLOW,axis='x')
        for z in (99,105,111):
            for dx in (-5,5):
                w.set(x+dx,y,z,WHITE)
                w.set(x+dx,y+1,z,BEAM)
                w.set(x+dx,y+2,z,'lantern')
    for dx in range(-4,5):
        for dz in range(-6,7):
            r=dx*dx*2.2+dz*dz
            if r<=38:
                w.set(x+dx,6,105+dz,'brick_slab' if r>25 else 'moss_block')
                if r<=25:
                    w.set(x+dx,7,105+dz,('fern','lily_of_the_valley','azalea','short_grass')[(dx+dz*5)%4])
    for z in (102,108):
        h=14 if z==102 else 17
        w.box(x,7,z,x,h,z,'oak_log')
        for dy,r in ((-2,2),(-1,3),(0,3),(1,2),(2,1)):
            for dx in range(-r,r+1):
                for dz in range(-r,r+1):
                    if dx*dx+dz*dz<=r*r+1 and (dx or dz or dy>0):
                        leaves=species if (dx+dz*2+dy)%5 else 'flowering_azalea_leaves'
                        w.set(x+dx,h+dy,z+dz,leaves,persistent=True)
        for k in (-1,1):
            w.set(x+k,h-2,z,'oak_log',axis='x')
            w.set(x+k*2,h-3,z,'shroomlight')
    for dx in range(-4,5):
        for dz in range(-6,7):
            rr=(dx/4)**2+(dz/6)**2
            if .75<=rr<=1.14:
                w.set(x+dx,23,105+dz,BRONZE)
                w.set(x+dx,22,105+dz,GLOW if (dx+dz)%2 else 'birch_slab',**({} if (dx+dz)%2 else {'type':'top'}))
    for dx,dz in ((-4,0),(4,0),(0,6),(0,-6)):
        w.box(x+dx,24,105+dz,x+dx,25,105+dz,'chain')
    for z in (100,110):
        for dx in (-3,3):
            w.box(x+dx,21,z,x+dx,25,z,'chain')
            w.set(x+dx,20,z,'lantern',hanging=True)


def partition(w,x,y,z1,z2,at,banner,side):
    w.box(x,y+1,z1,x,y+6,z2,WALL)
    w.box(x,y+2,z1+1,x,y+4,z2-1,GLASS)
    w.box(x,y+1,at-2,x,y+5,at+2,BEAM)
    w.box(x,y+1,at-1,x,y+3,at+1,'air')
    w.box(x,y+4,at-1,x,y+4,at+1,GLOW,axis='z')
    mark(w,x+(1 if side=='east' else -1),y+4,at,side,*banner)


def ground(w):
    y=5
    for x,side,words in ((32,'east',('维修工坊','工作台')), (42,'west',('储物间','手推车'))):
        partition(w,x,y,71,88,80,words,side)
    for x in (13,42):
        w.box(x,6,88,x+19,11,88,STEEL)
        w.box(x+1,8,88,x+18,10,88,GLASS)
        w.box(x+8,6,88,x+11,8,88,'air')
        w.box(x+8,9,88,x+11,9,88,WHITE)
    # Woodcraft and repair benches. The aisle passes between two islands.
    for z in (74,80,85):
        for x in (15,25):
            w.box(x,5,z-1,x+5,5,z+1,BLACK)
            w.box(x,6,z,x+5,6,z,'spruce_slab',type='top')
            w.set(x,6,z,'crafting_table')
            w.set(x+5,6,z,'barrel',facing='south')
            w.set(x+2,6,z,'cartography_table' if z==74 else 'crafting_table')
            model(w,x,7,z,'desk_lamp_1')
            model(w,x+1,7,z,'books',form=0)
            model(w,x+4,7,z,'pigment_bucket',form=1 if z==74 else 0)
            model(w,x+3,6,z+1,'bar_stool_raw_oak_wood','north')
            light(w,x+3,y,z)
    for z in (73,78,84):
        w.box(13,6,z,13,8,z+1,'barrel',facing='east')
        w.box(13,9,z,13,9,z+1,'oak_slab')
    w.box(17,6,72,27,8,72,STEEL)
    for x in range(17,28,2):
        w.set(x,7,73,'tripwire_hook',facing='south')
    for x in (45,51,57):
        for z in (73,82):
            w.box(x,6,z,x+1,6,z+4,SHALE)
            for zz in (z,z+4):
                w.box(x,6,zz,x+1,10,zz,STEEL)
            for layer in (7,9):
                for i in range(1,4):
                    w.box(x,layer,z+i,x+1,layer,z+i,R+('oak','birch','spruce')[(i+x+layer)%3]+'_planks_crate')
                w.box(x,layer+1,z,x+1,layer+1,z+4,'smooth_stone_slab',type='top')
    for x in (47,53,59):
        model(w,x,6,79,'cart_orange_concrete','west')
        light(w,x,5,79)
    for x in (16,25):
        w.box(x,6,93,x+5,6,93,'birch_slab',type='top')
        for xx in (x,x+5):
            w.set(xx,6,93,'barrel',facing='south')
        for xx in (x+1,x+4):
            model(w,xx,7,93,'laptop','south',form=0)
            model(w,xx,6,94,'office_chair_blue_wool','north')
        model(w,x+3,7,93,'desk_lamp_0')
        light(w,x+2,y,93)
    # Staff changing room, boots, lockers and mirrored washbasins.
    partition(w,32,y,117,138,128,('工服更衣','洗衣房'),'east')
    w.box(13,6,117,31,11,117,WALL)
    w.box(16,8,117,29,10,117,GLASS)
    w.box(13,5,118,31,5,138,TILE)
    for x in (15,22,29):
        for z in (120,131):
            w.box(x,6,z,x,8,z+4,BLUE)
            w.box(x,6,z,x,7,z+4,'barrel',facing='east')
            w.box(x,9,z,x,9,z+4,'spruce_slab')
            for dz in (1,3):
                model(w,x+1,8,z+dz,'mounted_clothes_'+str((x+dz)%16),'east')
            bench(w,x+1,y,z+4,'north',3 if x<29 else 2)
    for x in (17,19,24,26):
        model(w,x,6,118,'washing_machine' if x%3 else 'sink')
        model(w,x,7,118,'mounted_mirror')
    model(w,14,6,128,'mop_bucket')
    for x in (18,25):
        light(w,x,y,128)
    # South lobby. The desk is low, with a timber canopy and a geometric wave motif.
    w.box(42,5,118,61,5,138,MAPLE)
    w.box(43,6,125,51,6,125,BLUE)
    w.box(51,6,122,51,6,125,BLUE)
    w.box(43,10,125,51,10,125,FRAME,axis='x')
    w.box(43,11,125,51,11,125,BEAM,axis='x')
    w.box(45,10,125,49,10,125,GLOW,axis='x')
    mark(w,47,10,126,'south','湖畔之家','员工接待')
    for x in (45,49):
        model(w,x,7,125,'monitor_with_keyboard_and_mouse','north',form=0)
        model(w,x,6,124,'office_chair_blue_wool')
    model(w,43,7,125,'potted_flower_basket')
    model(w,51,7,125,'piled_paper_cups')
    w.box(43,6,120,51,10,120,FRAME)
    for x,h in enumerate((0,1,2,2,1,0,0,1,2),43):
        w.box(x,6,120,x,7+h,120,'cyan_terracotta')
        w.set(x,8+h,120,WHITE)
    for x in (54,60):
        planter(w,x,y,120)
        planter(w,x,y,136)
    lounge(w,56,y,126,'cyan')
    lounge(w,48,y,133,'orange')
    bench(w,55,y,134,'north',4)
    for x in (14,60):
        for z in (100,106,112):
            planter(w,x,y,z)
            light(w,x,y,z)
    for z in (108,111):
        bench(w,16,y,z,'south' if z==108 else 'north')
    for z in (99,102):
        bench(w,55,y,z,'south' if z==99 else 'north')


def dining(w,x,y,z,width,color):
    w.box(x,y+1,z,x+width-1,y+1,z,'spruce_slab',type='top')
    for i in (0,width-1):
        w.set(x+i,y+1,z,'spruce_stairs',half='top',facing='west' if not i else 'east')
    for i in range(0,width,2):
        for dz,f in ((1,'north'),(-1,'south')):
            model(w,x+i,y+1,z+dz,'chair_'+color+'_concrete',f)
        meal=('beef_plate','bread_with_egg','milk_tea','pudding','plate')[(x+i+z)%5]
        model(w,x+i,y+2,z,meal,'north' if i%4 else 'south')
    model(w,x+1,y+2,z,'potted_white_tulip')
    light(w,x+width//2,y,z)


def food(w):
    y=12
    # The open kitchen has a glazed serving hatch and a clear return aisle.
    partition(w,32,y,71,89,79,('开放厨房','取餐台'),'east')
    w.box(13,y,71,31,y,88,TILE)
    w.box(13,13,89,31,18,89,WALL)
    w.box(15,14,89,29,16,89,'air')
    w.box(15,13,89,29,13,89,'smooth_quartz')
    w.box(15,16,89,29,16,89,GLASS)
    w.box(15,17,89,29,17,89,BLUE)
    mark(w,22,17,90,'south','今日供应','热餐与点心')
    for x in range(16,30,2):
        model(w,x,14,89,('beef_plate','piled_plate','bread_with_egg','chocolate_cake')[x//2%4])
    w.box(14,13,73,30,13,73,MILK)
    for i,x in enumerate((15,16,18,20,22,24,26,28,30)):
        if i<2:
            for dy,p in ((1,'bottom'),(2,'top')):
                model(w,x,y+dy,73,'refrigerator',pos=p)
        elif i<5:
            w.set(x,13,73,'smoker',facing='south')
            model(w,x,14,73,'electric_steamer')
        else:
            model(w,x,13,73,'sink')
    w.box(16,16,73,29,16,73,'barrel',facing='south')
    for z in (78,84):
        for x in (16,25):
            w.box(x,13,z,x+4,13,z,STEEL)
            for i,foodpiece in enumerate(('kitchen_stuff_0','chopping_board','bread_with_egg','plate','piled_plate')):
                model(w,x+i,14,z,foodpiece if z==78 else ('small_coffee','pudding','milk','milk_tea','chocolate_cake')[i])
            w.box(x,17,z,x+4,17,z,'smooth_stone_slab',type='top')
            w.box(x+1,17,z,x+3,17,z,WHITE)
            for xx in (x,x+4):
                w.set(xx,18,z,'chain')
    # A conservatory cafe, with a planted pergola and on-site coffee bar.
    w.box(42,y,71,61,y,89,MAPLE)
    w.box(43,13,73,43,13,86,BLUE)
    w.box(43,13,86,49,13,86,BLUE)
    for i,z in enumerate((73,75,77,79,81,83,85)):
        model(w,43,14,z,('coffee_machine','piled_paper_cups','chocolate_milk','pudding','potted_fern','milk_tea','small_coffee')[i],'west')
        if i%2:
            model(w,42,13,z,'bar_stool_raw_oak_wood','east')
    w.box(44,17,86,49,17,86,BEAM,axis='x')
    w.box(44,18,86,49,18,86,BLUE)
    mark(w,47,17,87,'south','花园咖啡','烘焙与甜点')
    for x in (45,47,49):
        model(w,x,14,86,'chocolate_cake' if x==45 else 'bread_with_egg')
        model(w,x,13,87,'bar_stool_raw_oak_wood','north')
    for z in (75,82):
        dining(w,48,y,z,3,'green')
        dining(w,55,y,z,3,'orange')
    for x in (46,53,60):
        for z in (72,86):
            w.box(x,13,z,x,18,z,BEAM)
            w.set(x,17,z,GLOW)
        w.box(x,18,73,x,18,85,BEAM,axis='z')
        for z in (74,78,82,84):
            w.set(x,17,z,'flowering_azalea_leaves',persistent=True)
            if z==78:
                planter(w,x,y,z)
    for z in (74,78,82,85):
        model(w,61,13,z,'potted_tall_sakura','west')
    # Piano and lounge facing the indoor trees.
    lounge(w,51,y,93,'green')
    lounge(w,24,y,93,'light_blue')
    model(w,58,13,93,'electric_piano','west')
    model(w,57,13,93,'bar_stool_raw_dark_oak_wood','east')
    for x,z in ((14,93),(30,93),(44,93),(60,94)):
        planter(w,x,y,z)
    for x in (15,57):
        for z in (108,111) if x==15 else (100,103):
            bench(w,x,y,z,'north' if z%2 else 'south')
        for z in (98,112):
            light(w,x,y,z)
    # The south-facing dining gallery steps from communal tables to intimate bays.
    w.box(13,12,118,32,12,138,OAK)
    w.box(42,12,118,61,12,138,OAK)
    for x in (14,31,43,60):
        for z in (117,128,137):
            planter(w,x,y,z)
    for x,width,color in ((16,5,'blue'),(24,7,'cyan'),(44,7,'cyan'),(54,5,'blue')):
        for z in (121,127,133):
            dining(w,x,y,z,width,color)
    for x in (15,26,43,54):
        w.box(x,13,137,x+5,13,137,'birch_slab',type='top')
        for dx in (0,2,4):
            model(w,x+dx,13,136,'bar_stool_raw_dark_oak_wood','south')
            model(w,x+dx,14,137,'milk_tea' if dx==2 else 'bread_with_egg','north')
    arrow(w,y,130,('南窗  ·  餐厅','Lakeview'))


def room(w,x,sign,z,num,bunk):
    """Nine by eighteen rooms with desk, sleeper and window alcove."""
    y=19
    face='east' if sign<0 else 'west'
    away=OPP[face]
    def a(k):
        return x+sign*k
    tone=('blue','cyan','green','orange','red','light_blue','yellow','purple')[num-1]
    w.box(x,y+1,z,a(19),y+6,z,WALL)
    w.box(x,y+1,z+9,a(19),y+6,z+9,WALL)
    for outer in (z,z+9):
        if outer in (71,138):
            w.box(a(1),y+2,outer,a(18),y+5,outer,'air')
            w.box(a(1),y+1,outer,a(18),y+1,outer,BEAM,axis='x')
            for k in (6,14):
                w.box(a(k),y+2,outer,a(k),y+5,outer,BEAM)
    w.box(x,y+1,z,x,y+6,z+9,WALL)
    w.box(x,y+1,z+2,x,y+4,z+6,BEAM)
    w.box(x,y+3,z+3,x,y+3,z+5,GLOW,axis='z')
    for j,h in enumerate(('lower','upper')):
        w.set(x,y+1+j,z+4,'birch_door',facing=face,half=h,hinge='left')
    mark(w,a(-1),y+2,z+3,face,'湖舍  30'+str(num),'双层床' if bunk else '单人间')
    w.box(a(1),y+1,z+3,a(4),y+1,z+5,tone+'_carpet')
    w.box(a(2),y+1,z+1,a(5),y+3,z+1,'barrel',facing='south')
    w.box(a(2),y+4,z+1,a(5),y+4,z+1,'spruce_slab')
    w.box(a(2),y+1,z+8,a(5),y+3,z+8,'bookshelf')
    w.box(a(2),y+4,z+8,a(5),y+4,z+8,'spruce_slab')
    w.box(a(7),y+1,z+1,a(12),y+4,z+1,tone+'_terracotta')
    w.box(a(7),y+1,z+2,a(7),y+4,z+2,FRAME)
    w.box(a(10),y+1,z+2,a(10),y+4,z+2,FRAME)
    for level in ((1,4) if bunk else (1,)):
        for k,part in ((8,'head'),(9,'foot')):
            w.set(a(k),y+level,z+2,tone+'_bed',part=part,facing=face,occupied=False)
    if bunk:
        w.box(a(8),y+3,z+2,a(9),y+3,z+2,'spruce_slab',type='top')
        w.box(a(10),y+1,z+3,a(10),y+4,z+3,'ladder',facing='south')
    else:
        w.box(a(8),y+3,z+2,a(9),y+3,z+2,'spruce_slab',type='top')
        model(w,a(8),y+4,z+2,'books',form=1)
    w.set(a(11),y+1,z+2,'bookshelf')
    w.set(a(11),y+2,z+2,'lantern')
    w.box(a(7),y+1,z+4,a(13),y+1,z+6,'white_carpet')
    w.box(a(7),y+1,z+5,a(13),y+1,z+5,tone+'_carpet')
    w.box(a(7),y+1,z+8,a(13),y+1,z+8,'birch_slab',type='top')
    w.set(a(7),y+1,z+8,'bookshelf')
    w.set(a(13),y+1,z+8,'barrel',facing='north')
    model(w,a(10),y+2,z+8,'laptop','north',form=0)
    model(w,a(12),y+2,z+8,'desk_lamp_1','north')
    model(w,a(10),y+1,z+7,'office_chair_black_wool','south')
    model(w,a(7),y+2,z+8,'books','north',form=1)
    model(w,a(16),y+1,z+3,'cushion_armchair_'+tone+'_wool','south')
    model(w,a(16),y+1,z+6,'cushion_armchair_'+tone+'_wool','north')
    w.set(a(17),y+1,z+4,'oak_slab',type='top')
    model(w,a(17),y+2,z+4,'small_coffee',face)
    model(w,a(18),y+1,z+8,'potted_tall_maple',face)
    light(w,a(16),y,z+5)
    for i in (3,12):
        w.box(a(i),y+6,z+2,a(i),y+6,z+7,BEAM,axis='z')
        w.box(a(i),y+6,z+3,a(i),y+6,z+6,GLOW,axis='z')


def dorm(w):
    y=19
    for i,(x,d) in enumerate(((32,-1),(42,1))):
        for j,z in enumerate((71,80,120,129)):
            room(w,x,d,z,1+i*4+j,j<2)
    # Windowed reading niches on both sides of the library bridge.
    for x in (24,49):
        lounge(w,x,y,116,'green' if x<35 else 'cyan')
        for dx in (-7,7):
            w.box(x+dx,y+1,115,x+dx,y+3,118,'bookshelf')
            w.box(x+dx,y+4,115,x+dx,y+4,118,'birch_slab')
        w.box(x-3,24,119,x+3,24,119,PINE)
        mark(w,x,24,118,'north','湖畔书角','借阅与休息')
    # Bright wet rooms separated from each bedroom, with a lit shower in each stall.
    for left,right in ((13,32),(42,61)):
        w.box(left,y,90,right,y,96,TILE)
        w.box(left,20,96,right,25,96,WALL)
        w.box(left+1,23,96,right-1,24,96,'white_stained_glass')
        near=right if left==13 else left
        partition(w,near,y,90,95,93,('盥洗室','淋浴间'),'east' if left==13 else 'west')
        for x in (left+2,left+5,left+8):
            w.box(x,20,90,x,23,92,'light_blue_stained_glass')
            w.box(x+1,19,90,x+2,19,92,STONE)
            w.box(x+1,24,90,x+2,24,92,WHITE)
            w.set(x+1,23,90,'end_rod',facing='down')
            w.set(x+1,21,90,'stone_button',face='wall',facing='south')
            w.set(x+2,20,90,'water_cauldron',level=2)
            w.box(x+2,20,92,x+2,23,92,'white_stained_glass')
            w.box(x+1,22,92,x+1,23,92,'light_blue_stained_glass')
            for h,part in ((20,'lower'),(21,'upper')):
                w.set(x+1,h,92,'birch_door',facing='south',half=part)
        w.box(left+11,20,90,left+11,23,92,'light_blue_stained_glass')
        for dx in (12,15):
            model(w,left+dx,20,90,'toilet')
            w.box(left+dx+1,20,90,left+dx+1,23,92,'white_stained_glass')
            for h,part in ((20,'lower'),(21,'upper')):
                w.set(left+dx,h,92,'spruce_door',facing='south',half=part)
            w.box(left+dx,22,92,left+dx,23,92,'white_stained_glass')
        w.box(left+14,20,92,left+14,23,92,'white_stained_glass')
        for dx in (2,4,6,8,10,12):
            model(w,left+dx,20,95,'sink','north')
            model(w,left+dx,21,95,'mounted_mirror','north')
        for dx in (4,11,16):
            w.box(left+dx,25,91,left+dx,25,95,GLOW,axis='z')
    for x,z in ((15,109),(56,101)):
        bench(w,x,y,z,'south')
        light(w,x+1,y,z)
    for x,z in ((14,98),(14,112),(60,98),(60,112)):
        planter(w,x,y,z)
        light(w,x,y,z)


def build(w):
    levels(w)
    ground(w)
    food(w)
    dorm(w)
    atrium(w,27,'azalea_leaves')
    atrium(w,47,'cherry_leaves')
    stair(w,17,99,1)
    stair(w,55,111,-1)
