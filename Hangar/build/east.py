"""The gallery seen across the main hangar floor. All targets use floor Y."""

TARGETS={
    '北端维修接待处':[117,4,46],
    '北端调度办公室':[121,11,50],
    '东侧电气工作台':[123,4,72],
    '东侧检修区':[120,4,92],
    '东侧轮组工位':[121,4,111],
    '投影幕后的维护通道':[118,11,92],
    '夹层备件架':[122,11,108],
    '南端值班休息室':[117,4,138],
    '南端简报室':[118,11,135],
}

STEEL='gray_concrete'
TRIM='polished_deepslate'
PANEL='white_concrete'
PAINT='yellow_terracotta'
TAPE='yuushya:warning_sign'
GLASS='gray_stained_glass'


def prop(w,x,y,z,kind,face='west',**other):
    w.set(x,y,z,'yuushya:'+kind,facing=face,**other)


def rail(w,x,y,z,X,Z,face='west'):
    for i in range(max(X-x,Z-z)+1):
        a=x+(X!=x)*i
        b=z+(Z!=z)*i
        pos='middle'
        if i==0:pos='left' if face in ('west','south') else 'right'
        if (a,b)==(X,Z):pos='right' if face in ('west','south') else 'left'
        prop(w,a,y,b,'fence_yellow_concrete',face,pos=pos)


def pair(w,x,y,z,face):
    """Two manual, windowed door leaves, with the hinges at the jambs."""
    for i in range(2):
        for j in range(2):
            prop(w,x+i*(face!='west'),y+j,z+i*(face=='west'),
                 'white_windows_door',face,half=('lower','upper')[j],
                 hinge=('left','right')[i^(face!='north')],open=False)


def office(w,m,south):
    # Both end modules have a continuous steel belt, glazed ribbon windows,
    # double entry, a door off the gallery and rooftop HVAC.
    a,b=m-8,m+8
    d=1 if south else -1
    end=m+d*8
    inner=m-d*8
    inf='north' if south else 'south'
    outf='south' if south else 'north'
    for f in (4,11):
        w.box(115,f,a,129,f,b,'light_gray_concrete' if f==4 else 'yuushya:gray_tile')
        for x in (115,129):
            w.box(x,f+1,a,x,f+6,b,PANEL)
            w.box(x,f+1,a,x,f+1,b,'light_gray_concrete')
        for z in (a,b):
            w.box(115,f+1,z,129,f+6,z,PANEL)
            w.box(115,f+1,z,129,f+1,z,'light_gray_concrete')
            for x in (115,129):
                w.box(x,f+1,z,x,f+6,z,STEEL)
            for x in (118,125):
                w.box(x,f+3,z,x+2,f+4,z,GLASS)
                w.box(x,f+2,z,x+2,f+2,z,'polished_andesite')
        if f==4:
            for z in (m-6,m+3):
                w.box(115,f+3,z,115,f+4,z+3,GLASS)
                w.box(115,f+2,z,115,f+2,z+3,'polished_andesite')
            pair(w,115,f+1,m-1,'west')
            for x in (118,124):
                pair(w,x,f+1,end,outf)
                w.box(x,f+3,end,x+1,f+3,end,PANEL)
            w.set(115,9,m,'sea_lantern')
            w.sign(114,8,m,'west',['E-04' if south else 'E-01','CREW ROOM' if south else 'SERVICE','值班休息室' if south else '维修接待'])
            prop(w,114,5,m-7,'fire_extinguisher')
            w.set(122,9,end,'sea_lantern')
            prop(w,122,8,end+d,'clock_black_concrete',outf)
            for x in (116,128):
                prop(w,x,5,end+d,'fire_extinguisher',outf)
        else:
            w.box(115,14,m-6,115,15,m+6,GLASS)
            w.box(115,13,m-6,115,13,m+6,'polished_andesite')
            for z in (m-3,m+2):
                w.box(115,14,z,115,15,z,STEEL)
            pair(w,122,f+1,inner,inf)
            w.sign(121,13,inner-d,inf,['E-05' if south else 'E-02','BRIEFING' if south else 'DISPATCH','简报室' if south else '维修调度'])
        for x in (119,125):
            for z in (m-4,m+4):
                w.box(x-1,f+6,z,x+1,f+6,z,'sea_lantern')
                w.box(x-1,f+5,z,x+1,f+5,z,'iron_trapdoor',half='top')
        prop(w,128,f+5,m,'air_conditioner')
        prop(w,116,f+5,m+6,'ceiling_cctv_camera','east')
    w.box(115,18,a,129,18,b,'polished_andesite')
    for y in (11,18):
        w.box(115,y,a,115,y,b,STEEL)
        for z in (a,b):w.box(115,y,z,129,y,z,STEEL)
    rail(w,115,19,a,115,b)
    rail(w,116,19,a,128,a,'north')
    rail(w,116,19,b,128,b,'south')
    for z in (m-5,m-1,m+3):
        w.box(124,19,z,126,19,z+1,'light_gray_concrete')
        prop(w,123,19,z,'air_conditioning_condenser',form=0)
        w.box(124,20,z,125,20,z+1,'iron_trapdoor',half='bottom')
        w.box(127,19,z,128,19,z,'polished_andesite_slab')
    w.box(128,19,m-5,128,19,m+3,'polished_andesite_slab')
    if south:
        # Ground-floor coffee counter and seating groups.
        w.box(128,5,m-6,128,5,m+6,'yuushya:raw_spruce_drawer',facing='west')
        for dz,k in ((-6,'mini_printer'),(-3,'coffee_machine'),(-1,'paper_cup'),(1,'piled_paper_cups'),(5,'piled_magazine')):
            prop(w,128,6,m+dz,k)
        prop(w,126,5,m-7,'water_dispenser','south')
        for dz in (-4,4):
            w.box(120,5,m+dz-1,122,5,m+dz+1,'polished_andesite_slab',type='top')
            for x in (120,122):
                for off,face in ((-2,'south'),(2,'north')):
                    prop(w,x,5,m+dz+off,'cushion_armchair_gray_wool',face)
            prop(w,121,6,m+dz,'piled_magazine')
            prop(w,120,6,m+dz+1,'paper_cup')
        # Daily briefing table, display and paperwork.
        w.box(120,12,m-3,124,12,m+3,'smooth_stone_slab',type='top')
        for x in (120,124):
            for z in (m-3,m+3):w.set(x,12,z,'stripped_spruce_wood')
        for z in range(m-3,m+4,2):
            prop(w,119,12,z,'office_chair_black_wool','east')
            prop(w,125,12,z,'office_chair_black_wool')
        for x,dz,k,face in ((120,1,'laptop','west'),(124,-3,'piled_magazine','east'),(122,-1,'paper_cup','south'),(124,3,'laptop','east')):
            prop(w,x,13,m+dz,k,face)
        w.box(119,13,b-1,125,16,b-1,TRIM)
        w.box(120,14,b-1,124,15,b-1,'cyan_terracotta')
        prop(w,127,15,b-1,'round_clock_black_concrete','north')
        w.box(128,12,m-5,128,12,m+4,'yuushya:raw_oak_drawer',facing='west')
        prop(w,128,13,m+2,'books')
        prop(w,128,13,m-5,'printer')
    else:
        # Check-in counter facing the main hall, job folders and parts stores.
        w.box(120,5,m-3,120,5,m+3,'yuushya:raw_spruce_drawer',facing='east')
        w.box(121,5,m+3,123,5,m+3,'smooth_stone_slab',type='top')
        for i in (-2,1):
            prop(w,120,6,m+i,'monitor_with_keyboard_and_mouse','east',form=1)
            prop(w,122,5,m+i,'office_chair_black_wool')
        prop(w,120,6,m,'telephone_0','east')
        prop(w,120,6,m+3,'piled_magazine')
        prop(w,128,5,m-6,'water_dispenser')
        prop(w,128,5,m+6,'tall_safe')
        for z in range(m-4,m+5):
            for y in (5,6,7):
                prop(w,128,y,z,'goods_shelf_boxes' if (y+z)%3 else 'goods_shelf_mini_boxes')
        for z in range(m-6,m+7,4):
            for y in (5,6):w.set(127,y,z,'barrel',facing='west')
        prop(w,116,5,m+6,'wastepaper_basket','east')
        for z in (m-4,m+2):
            w.box(117,12,z,126,12,z,'smooth_stone_slab',type='top')
            for x in (117,121,126):prop(w,x,12,z,'raw_spruce_drawer','south')
            for x in (118,122,125):
                prop(w,x,13,z,'monitor_with_keyboard_and_mouse','south',form=1)
                prop(w,x,12,z+1,'office_chair_black_wool','north')
            prop(w,120,13,z,'telephone_0','south')
            prop(w,126,13,z,'desk_lamp_0','south')
        w.box(128,12,m-6,128,12,m+6,'yuushya:raw_oak_vertical_drawer',facing='west')
        for i,k in ((2,'printer'),(0,'books'),(-4,'piled_magazine'),(5,'fan')):prop(w,128,13,m+i,k)
        w.box(119,14,a+1,124,16,a+1,'green_terracotta')
        for x in (120,123):w.sign(x,15,a+2,'south',['JOB LIST','A   B   C   D' if x==120 else 'AM     PM'])
        prop(w,126,15,a+1,'round_clock_black_concrete','south')


def stair(w,z,d):
    face='south' if d==1 else 'north'
    w.air(122,10,z,124,11,z+6*d)
    for x in (121,125):
        for i in range(7):
            w.set(x,5+i,z+i*d,TRIM)
            if i: w.set(x,4+i,z+i*d,STEEL)
            prop(w,x,6+i,z+i*d,'fence_yellow_concrete','west' if x==121 else 'east',pos='middle')
            if i!=6:prop(w,x,12,z+i*d,'fence_yellow_concrete','west' if x==121 else 'east',pos='middle')
        w.box(x,5,z+6*d,x,10,z+6*d,STEEL)
        w.set(x,5,z+6*d,TAPE)
    w.stairs(122,5,z,face,3,7,'rechiseled:iron_block_plated_stairs')
    for i in range(1,7):
        w.box(122,4+i,z+i*d,124,4+i,z+i*d,'rechiseled:iron_block_plated_stairs',
              facing='north' if d==1 else 'south',half='top')
    rail(w,121,12,z-d,125,z-d,'north' if d==1 else 'south')
    w.sign(120,6,z+6*d,'west',['LEVEL 02','夹层楼梯','↑'])


def rack(w,x,y,a,b,loaded=True):
    """Two steel shelves, separated by enough height for stacked boxes."""
    for z in (a,b):
        w.box(x,y,z,x,y+5,z,'yuushya:steel_structure_vertical',facing='west')
    for h in (y,y+3):
        w.box(x,h,a+1,x,h,b-1,'polished_andesite_slab',type='top')
        for z in range(a+1,b):
            if (x+z+h)%4 and (loaded or (h==y and z%2)):
                prop(w,x,h+1,z,('crate','package_0','packed_crate','big_package','package_1')[(x*7+z+h)%5])


def gallery(w):
    w.box(115,11,55,129,11,129,'polished_andesite')
    w.box(115,11,55,115,11,129,STEEL)
    w.box(129,5,55,129,10,129,'light_gray_concrete')
    w.box(129,5,55,129,5,129,STEEL)
    w.box(129,6,55,129,6,129,PAINT)
    rail(w,115,12,55,115,129)
    for z in (66,79,92,105,118):
        w.box(115,5,z,115,10,z,STEEL)
        w.set(115,5,z,TAPE)
        w.box(116,10,z,129,10,z,STEEL)
        w.set(116,9,z,'polished_deepslate_stairs',facing='west',half='top')
    for z in (66,79,105,118):
        w.box(122,5,z,128,9,z,PANEL)
        w.box(122,5,z,128,5,z,STEEL)
        w.box(122,6,z,128,6,z,PAINT)
    for z in (60,72,85,99,112,124):
        for x in (118,125):
            if x==125 and z in (60,124):continue
            w.box(x,10,z-2,x,10,z+2,'sea_lantern')
            w.box(x,9,z-2,x,9,z+2,'iron_trapdoor',half='top')
    stair(w,64,-1)
    stair(w,120,1)
    # Continuous, shallow festoon across the fascia, with drops to the bulbs.
    for z in range(55,130):
        w.set(114,10,z,'chain',axis='z')
        if z%3==1:
            w.set(114,11,z,STEEL)
            w.set(114,10,z,'chain',axis='y')
            h=8 if abs((z-66)%13-6)<3 else 9
            if h==8:w.set(114,9,z,'chain',axis='y')
            w.set(114,h,z,'lantern',hanging=True)
    for z in (55,66,79,92,105,118,129):
        w.set(114,11,z,TRIM)
        w.set(114,10,z,STEEL)
    # White projector cloth with a dark surround and twin braces behind.
    w.box(115,13,82,115,21,102,TRIM)
    w.box(115,14,83,115,20,101,'white_concrete')
    for z in (82,102):
        w.box(115,12,z,115,13,z,STEEL)
        w.box(116,12,z,116,21,z,'yuushya:steel_structure_vertical',facing='west')
        w.box(116,12,z,117,12,z,'polished_andesite_slab')
    w.box(116,17,83,116,17,101,'yuushya:steel_structure_horizontal',facing='west')
    # Safety board alongside the screen, with signs legible from the apron.
    w.box(115,12,106,115,13,114,'smooth_quartz')
    for z in (106,114):w.box(115,12,z,115,13,z,'red_concrete')
    for z in (108,112):
        w.sign(114,13,z,'west',['','NO SMOKING','严禁烟火'],'birch','red')
    w.sign(114,12,110,'west',['','禁止吸烟'],'birch','red')
    for z in (70,84,96,108):
        rack(w,127,12,z,z+6)
    for z in (67,79,101,114):
        for i in range(3):
            for j in range(2):
                prop(w,120+j,12,z+i,'packed_crate' if i%2 else 'crate_horizontal')
                if i!=2:prop(w,120+j,13,z+i,'crate' if j else 'package_1')
    for z in (56,124):
        w.box(117,12,z,118,13,z+3,'green_terracotta')
        w.box(117,14,z+1,118,14,z+2,'green_terracotta')
        for i in (z,z+3):w.box(117,12,i,118,13,i,'barrel',facing='west')
    for z in (63,74,86,100,112,121):
        prop(w,116,12,z,'work_light','east',form=1)
        w.set(116,13,z,'light',level=12)


def workshop(w):
    # Open stations, with the workbenches at the rear and a clear cross aisle.
    for z in (72,112):
        w.box(128,5,z-5,128,5,z+5,'smooth_stone_slab',type='top')
        for i in (-5,-1,2,5):w.set(128,5,z+i,'barrel',facing='west')
        for i,k in ((-5,'desk_lamp_0'),(-3,'stonecutter'),(-1,'piled_magazine'),(2,'work_light'),(4,'unboxed_package')):
            if k=='stonecutter':w.set(128,6,z+i,k,facing='west')
            else:prop(w,128,6,z+i,k)
        w.box(128,7,z-4,128,7,z+4,'iron_trapdoor',half='top')
        for i in (-4,-2,1,4):prop(w,128,8,z+i,'goods_shelf_boxes')
        for i in (-4,3):w.set(126,5,z+i,'anvil',facing='west')
        prop(w,124,5,z+3,'cart_red_concrete')
        prop(w,118,5,z-4,'tall_work_light','east')
        w.set(118,7,z-4,'light',level=14)
    for z in (81,94):rack(w,127,5,z,z+9)
    for z in (79,105):
        rack(w,119,5,z-3,z+3,False)
        prop(w,116,5,z+1,'fire_extinguisher')
    for z in (86,99):
        for x in range(121,124):
            for j in (0,1):
                prop(w,x,5,z+j,'crate_vertical')
                if x>=122:prop(w,x,6,z+j,'packed_crate')
        prop(w,119,5,z,'foldable_ladder_yellow_concrete','south')
    for z in range(109,115):
        prop(w,118,5,z,'wheel')
    for z in (69,71,73):
        prop(w,120,5,z,'gas_tank')
        prop(w,119,5,z,'gas_tank')
    for z in (57,125):
        for j in range(3):
            for i in range(2):
                prop(w,127+i,5,z+j,'crate')
                prop(w,127+i,6,z+j,'package_0')
        prop(w,117,5,z,'floor_fan','west',form=1)
        prop(w,116,5,z+2,'unboxed_package')
    # Yellow station letters on the two white end partitions.
    for z,pattern in ((66,('1111','1000','1000','1111')),(118,('1110','1001','1001','1110'))):
        for j,row in enumerate(pattern):
            for i,v in enumerate(row):
                if v=='1':w.set(124+i,9-j,z,'yellow_terracotta')
    for z,k in ((66,'ELECTRICAL'),(79,'TOOL CRIB'),(92,'SPARES'),(105,'WHEELS'),(118,'SERVICE')):
        w.sign(114,7,z,'west',['EAST',k])


def apron(w):
    for z in (38,130):
        w.box(112,4,z-1,114,4,z+17,'red_terracotta')
        end=z-2 if z==38 else z+17
        w.box(114,4,end,129,4,end+1,'red_terracotta')
    for z in (54,121):
        w.box(110,4,z,120,4,z+9,'red_terracotta')
        for i in (z,z+9):
            w.box(110,4,i,113,4,i,'red_concrete')
        for i in (z+1,z+7):prop(w,110,5,i,'cone')
        prop(w,112,5,z+5,'cart_gray_concrete','north')
        w.box(114,5,z+3,114,5,z+6,'polished_andesite_slab',type='top')
        for i in (z+3,z+6):prop(w,114,5,i,'raw_spruce_drawer')
        prop(w,114,6,z+3,'work_light',form=1)
        prop(w,114,6,z+5,'piled_magazine')
    for x,z,face in ((112,77,'south'),(110,101,'north'),(112,115,'west')):
        prop(w,x,5,z,'cart_red_concrete',face)
        prop(w,x+1,5,z+1,'tall_work_light',face)
        w.set(x+1,7,z+1,'light',level=13)
        prop(w,x+1,5,z-1,'unboxed_package','north')


def build(w):
    apron(w)
    office(w,46,False)
    office(w,138,True)
    gallery(w)
    workshop(w)
