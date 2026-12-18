"""West gallery, workshops and the decorated spruce beside the south apron."""
from math import atan2, cos, hypot, pi, sin
from random import Random

TARGETS = {
    '西北·急救室': [44, 4, 44],
    '西北·档案与签派': [43, 11, 49],
    '西侧·收货间': [42, 4, 58],
    '西侧·电气间': [41, 4, 67],
    '西侧·工具间': [41, 4, 77],
    '西侧·金工间': [41, 4, 87],
    '西侧·轮组间': [41, 4, 97],
    '西侧·维修接待': [42, 4, 115],
    '西侧·上层料架': [44, 11, 86],
    '西南·休息室': [45, 4, 137],
    '西南·值班室': [43, 11, 130],
    '圣诞树前': [59, 4, 115],
}

WALL = 'white_concrete'
BEAM = 'gray_concrete'
SILL = 'polished_andesite'
PLATE = 'rechiseled:iron_block_plated'
FRAME = 'rechiseled:iron_block_framed'
DECK = 'rechiseled:andesite_tiles'
TREAD = 'rechiseled:iron_block_plated_stairs'
GLASS = 'black_stained_glass'
SHELF = 'polished_andesite_slab'


def prop(w, x, y, z, item, direction='east', **kw):
    w.set(x, y, z, 'yuushya:' + item, facing=direction, **kw)


def doorway(w, x, y, z, face, label, title):
    """Pair of hinged doors between two slit windows in a steel portal."""
    dx, dz = {'east': (1, 0), 'south': (0, 1), 'north': (0, -1)}[face]
    for j in range(-2, 4):
        a, b = x + abs(dz)*j, z + dx*j
        w.box(a, y+1, b, a, y+4, b, SILL if j in (-2, 3) else PLATE)
        if j in (-1, 2):
            w.box(a, y+2, b, a, y+3, b, GLASS)
        elif j in (0, 1):
            hinge = ('left', 'right')[j if face != 'south' else 1-j]
            for dy, half in ((1, 'lower'), (2, 'upper')):
                w.set(a, y+dy, b, 'birch_door', facing=face, half=half, hinge=hinge)
        if j in (0, 1):
            w.set(a, y+4, b, 'sea_lantern')
    w.sign(x+dx, y+3, z+dz, face, ['', label, title, ''], 'warped')


def rack(w, x, y, lo, hi, seed):
    """Steel uprights, three shelves, mixed cartons with space between stacks."""
    rng = Random(seed)
    for z in (lo, hi):
        for h in range(5):
            prop(w, x, y+1+h, z, 'steel_structure_vertical')
    for j in range(3):
        a = y+1+j*2
        w.box(x, a, lo+1, x, a, hi-1, SHELF, type='top')
        for z in range(lo+1, hi):
            if rng.random() < (.42 if j == 2 else .17):
                continue
            choice = rng.randrange(7)
            if choice < 3:
                w.set(x, a+1, z, ('barrel', 'brown_terracotta', 'stripped_spruce_wood')[choice],
                      **({'facing': 'east'} if choice == 0 else {}))
            else:
                prop(w, x, a+1, z, ('package_0', 'package_1', 'unboxed_package',
                                    'bottle_container_blue_concrete')[choice-3])


def desk(w, x, y, z, facing, model='monitor_with_keyboard_and_mouse'):
    dx = -1 if facing == 'west' else 1
    for k in (-1, 1):
        w.set(x, y+1, z+k, 'barrel', facing=facing)
    w.set(x, y+1, z, 'spruce_slab', type='top')
    prop(w, x, y+2, z, model, facing, form=1)
    prop(w, x, y+2, z-1, 'desk_lamp_0', facing)
    prop(w, x, y+2, z+1, 'mug' if z % 2 else 'telephone_0', facing)
    prop(w, x+dx, y+1, z, 'office_chair_black_concrete', 'east' if dx < 0 else 'west')


def downlights(w, y, zs, xs=(38, 43)):
    for x in xs:
        for z in zs:
            for k in (-1, 0, 1):
                prop(w, x, y, z+k, 'fluorescent_lamp', 'east', form=1)
            w.set(x, y-1, z, 'light', level=14)


def string_lights(w, x, y, lo, hi, pitch):
    """Sparse pendants on an actual sagging chain under the eaves."""
    for z in range(lo, hi+1):
        k = (z-lo) % pitch
        height = y - int(2 <= k <= pitch-2 and z < hi-1)
        w.set(x, height, z, 'chain', axis='z')
        if k in (2, pitch-1):
            w.set(x, y, z, 'chain', axis='y')
        if k in (0, pitch//2):
            w.set(x, height, z, 'chain', axis='y')
            w.set(x, height-1, z, 'lantern', hanging=True)
        elif k in (3, pitch-3):
            w.set(x, height-1, z, 'end_rod', facing='down')


def end_block(w, lo, hi, south):
    center = (lo+hi)//2
    inner = lo if south else hi
    # The two-storey office face stands four blocks proud of the service rooms.
    w.box(35, 4, lo, 49, 4, hi, DECK)
    w.box(50, 4, lo, 55, 4, hi, 'red_concrete')
    w.box(35, 11, lo, 49, 11, hi, DECK)
    w.box(35, 18, lo, 49, 18, hi, PLATE)
    for x in (35, 49):
        w.box(x, 5, lo, x, 17, hi, WALL)
    for z in (lo, hi):
        w.box(35, 5, z, 49, 17, z, WALL)
        w.box(49, 5, z, 49, 17, z, BEAM)
    for y in (5, 11, 18):
        for z in (lo, hi):
            w.box(35, y, z, 49, y, z, BEAM)
        w.box(49, y, lo, 49, y, hi, BEAM)
    for base in (4, 11):
        for a, b in ((lo+2, center-4), (center+4, hi-2)):
            w.box(49, base+3, a, 49, base+4, b, GLASS)
            w.box(49, base+2, a, 49, base+2, b, 'smooth_stone')
        if base == 11:
            w.box(49, 14, center-2, 49, 15, center+2, GLASS)
        for z in (lo, hi):
            w.box(37, base+3, z, 39, base+4, z, GLASS)
            if base == 4 or z != inner:
                w.box(42, base+3, z, 46, base+4, z, GLASS)
        downlights(w, base+6, range(lo+4, hi-2, 6), (39, 45))
    doorway(w, 49, 4, center-1, 'east', 'W-06' if south else 'W-00',
            'CREW ROOM' if south else 'FIRST AID')
    doorway(w, 43, 11, inner, 'north' if south else 'south', 'W / 2F',
            'DUTY OFFICE' if south else 'RECORDS')
    # The front cap carries the power cord and a shallow shadow line.
    w.box(50, 18, lo, 50, 18, hi, 'polished_blackstone_slab', type='top')
    string_lights(w, 50, 17, lo, hi, 10)
    prop(w, 50, 5, center+4, 'fire_extinguisher')
    prop(w, 48, 9, center, 'round_clock_black_concrete', 'west')
    prop(w, 48, 16, center+3, 'air_conditioner', 'west')
    # Twin roof-mounted HVAC ducts, fan guards and short turned exhaust stacks.
    for z in (lo+5, lo+8):
        w.box(36, 19, z, 43, 19, z, 'light_gray_concrete')
        w.box(39, 19, z, 40, 19, z, FRAME)
        prop(w, 44, 19, z, 'air_conditioning_condenser', form=0)
        w.set(36, 20, z, SILL)
        w.set(37, 20, z, 'polished_andesite_stairs', facing='west')
        w.set(36, 21, z, 'iron_trapdoor', half='bottom')
    for z in (lo+2, hi-2):
        w.set(47, 5, z, 'cauldron')
        w.set(47, 6, z, 'azalea_leaves', persistent=True)
        w.set(47, 12, z, 'barrel', facing='up')
        w.set(47, 13, z, 'potted_fern')


def furnish_wings(w):
    # Cold-weather first aid room with privacy screens, handwashing and intake.
    for z in (39, 43, 47):
        for x, part in ((37, 'head'), (38, 'foot')):
            w.set(x, 5, z, 'white_bed', facing='west', part=part)
        w.set(37, 5, z+1, 'barrel', facing='east')
        prop(w, 37, 6, z+1, 'bottle')
        w.box(36, 5, z+2, 39, 6, z+2, 'cyan_stained_glass')
        w.box(36, 7, z+2, 39, 7, z+2, 'white_stained_glass')
    w.box(41, 6, 37, 45, 9, 37, WALL)
    w.box(42, 8, 37, 44, 8, 37, 'red_concrete')
    w.box(43, 7, 37, 43, 9, 37, 'red_concrete')
    w.set(43, 5, 38, 'cauldron')
    prop(w, 43, 6, 38, 'incandescent_lamp', 'south', face='wall')
    desk(w, 44, 4, 50, 'west', 'laptop')
    w.box(37, 5, 52, 41, 6, 52, PLATE)
    for x in (37, 39, 41):
        prop(w, x, 7, 52, 'basket_white_concrete', 'north')
    # Records office with paired steel racks and three separate desks.
    for z in (37, 46):
        rack(w, 36, 11, z, z+6, z)
    desk(w, 40, 11, 40, 'east')
    desk(w, 46, 11, 40, 'west')
    desk(w, 46, 11, 48, 'west', 'monitor_with_tablet')
    for z in (46, 47, 48, 49):
        w.set(39, 12, z, 'barrel', facing='east')
    prop(w, 39, 13, 46, 'printer')
    prop(w, 39, 13, 49, 'telephone_0')
    # Galley and crew tables. Chairs are kept clear of the walkway.
    for z in range(129, 145):
        w.set(36, 5, z, 'barrel', facing='east')
        w.set(36, 8, z, 'birch_trapdoor', half='top')
    for z, item in ((129, 'coffee_machine'), (131, 'sorted_mug'), (132, 'piled_paper_cups'),
                    (137, 'bottle_container_green_concrete'), (142, 'mug')):
        prop(w, 36, 6, z, item)
    w.set(36, 5, 135, 'cauldron')
    w.set(36, 5, 141, 'smoker', facing='east')
    for z in (132, 141):
        for x in range(40, 44):
            w.set(x, 5, z, 'spruce_slab', type='top')
            if x != 42:
                prop(w, x, 5, z-1, 'chair_cyan_concrete', 'south')
                prop(w, x, 5, z+1, 'chair_cyan_concrete', 'north')
        prop(w, 40, 6, z, 'mug')
        prop(w, 42, 6, z, 'paper_cup')
        w.set(43, 6, z, 'potted_red_tulip')
    for z in (131, 142, 143, 144):
        prop(w, 47, 5, z, 'cushion_armchair_red_wool', 'west')
    w.box(45, 5, 142, 45, 5, 144, 'dark_oak_slab')
    # Duty office: dispatch consoles face the hall, plus a chart table.
    for z in (131, 137, 143):
        desk(w, 47, 11, z, 'west')
    desk(w, 37, 11, 130, 'east', 'laptop')
    w.box(40, 12, 135, 42, 12, 139, 'smooth_stone_slab', type='top')
    for z in (135, 137, 139):
        prop(w, 39, 12, z, 'office_chair_gray_concrete')
        prop(w, 43, 12, z, 'office_chair_gray_concrete', 'west')
    prop(w, 40, 13, 137, 'laptop', 'west', form=1)
    prop(w, 42, 13, 139, 'mug')
    prop(w, 41, 13, 135, 'telephone_0')
    w.box(36, 13, 134, 36, 15, 141, 'cyan_terracotta')
    for y, z in ((14, 135), (14, 137), (13, 140), (15, 138)):
        w.set(37, y, z, 'birch_button', facing='east', face='wall')
    w.box(36, 12, 144, 40, 13, 144, 'bookshelf')
    prop(w, 38, 14, 144, 'mini_printer')


def corridor(w):
    w.box(35, 4, 55, 45, 4, 125, DECK)
    w.box(35, 5, 55, 35, 10, 125, WALL)
    w.box(45, 5, 62, 45, 10, 125, WALL)
    w.box(45, 5, 62, 45, 5, 125, SILL)
    w.box(35, 11, 55, 50, 11, 125, DECK)
    w.box(50, 11, 55, 50, 11, 125, BEAM)
    for z in (62, 72, 82, 92, 102):
        w.box(36, 5, z, 44, 10, z, WALL)
        w.box(45, 5, z, 45, 10, z, 'light_gray_concrete')
    for i, title in enumerate(('ELECTRICAL', 'TOOL ROOM', 'METALWORK', 'WHEEL SHOP')):
        z = 67 + i*10
        doorway(w, 45, 4, z, 'east', f'W-0{i+1}', title)
        downlights(w, 10, [z])
        w.box(46, 4, z, 50, 4, z+1, 'light_gray_concrete')
        w.box(50, 4, z, 50, 4, z+1, 'yellow_terracotta')
        prop(w, 46, 5, z+4, 'fire_extinguisher')
    doorway(w, 45, 4, 115, 'east', 'W-05', 'SERVICE')
    for z in (105, 110, 120):
        w.box(45, 7, z, 45, 8, z+2, GLASS)
    downlights(w, 10, [58, 106, 114, 121])
    # Mezzanine edge, bolted beams and a warm festoon over the workshop doors.
    for z in range(55, 126):
        prop(w, 50, 12, z, 'fence_yellow_concrete', 'east',
             pos='left' if z == 55 else 'right' if z == 125 else 'middle')
    for lo, hi in ((66, 104), (112, 125)):
        w.box(49, 10, lo, 49, 10, hi, 'polished_blackstone_slab', type='top')
        string_lights(w, 50, 10, lo, hi, 10)
    for z in (56, 72, 82, 92, 102, 113, 124):
        w.box(46, 10, z, 49, 10, z, BEAM)
        w.set(46, 9, z, 'polished_blackstone_stairs', facing='west', half='top')
    for z in (56, 102, 124):
        for y in range(5, 10):
            prop(w, 49, y, z, 'steel_structure_vertical')
        w.set(49, 5, z, 'yellow_concrete')
    # Two independent staircases keep the gallery accessible from either end.
    for start, dz in ((65, -1), (105, 1)):
        face = 'north' if dz < 0 else 'south'
        w.air(47, 10, start, 49, 12, start+6*dz)
        w.stairs(47, 5, start, face, 3, 7, TREAD)
        for i in range(7):
            z = start+dz*i
            h = 5+i
            if i:
                w.box(47, h-1, z, 49, h-1, z, 'polished_blackstone_stairs',
                      facing='south' if dz < 0 else 'north', half='top')
            for x in (46, 50):
                if h < 11:
                    w.set(x, h, z, 'polished_blackstone')
                if h != 10:
                    prop(w, x, h+1, z, 'handrail_middle_yellow_concrete', face, form=0)
            if i < 6:
                prop(w, 46, 12, z, 'fence_yellow_concrete', 'east', pos='middle')
        for x in range(47, 50):
            prop(w, x, 12, start-dz, 'fence_yellow_concrete', face, pos='middle')
    # Open receiving bay beside the stairs.
    rack(w, 36, 4, 55, 61, 8)
    for x, z, h in ((39, 56, 2), (40, 56, 1), (39, 57, 1), (41, 60, 2)):
        w.box(x, 5, z, x, h+4, z, 'barrel', facing='east')
        prop(w, x, 5+h, z, 'package_1')
    prop(w, 44, 5, 60, 'cart_yellow_concrete', 'south')
    # Open racking upstairs. Keep the continuous gallery clear on both sides.
    for z in (57, 67, 77, 89, 98, 108, 117):
        rack(w, 36, 11, z, z+6, z*5)
    for z in (66, 76, 97):
        rack(w, 41, 11, z, z+6, z*7)
    for z in (60, 72, 88, 101, 113, 120):
        w.box(38, 12, z, 39, 12, z+1, 'barrel', facing='east')
        w.set(38, 13, z, 'stripped_spruce_wood')
        prop(w, 39, 13, z+1, 'uncovered_package')
    for z in (68, 89, 108):
        prop(w, 45, 12, z, 'cart_gray_concrete', 'south')
        prop(w, 44, 12, z+1, 'package_0')
    prop(w, 45, 12, 74, 'foldable_ladder_yellow_concrete')
    for z in (63, 77, 92, 108, 122):
        w.set(42, 15, z, 'light', level=11)


def workshop_tools(w):
    # W1. Fuse banks and high-voltage cabinets with indicator lights.
    for z in (64, 66, 68, 70):
        w.box(36, 5, z, 36, 8, z+1, PLATE)
        w.set(36, 6, z, 'observer', facing='west')
        w.set(37, 7, z, 'lever', face='wall', facing='east')
        w.set(37, 7, z+1, 'stone_button', face='wall', facing='east')
        w.set(36, 8, z, 'lime_concrete' if z != 68 else 'orange_concrete')
        prop(w, 36, 9, z, 'pipe_horizontal')
        prop(w, 36, 9, z+1, 'pipe_horizontal')
    desk(w, 43, 4, 65, 'west', 'monitor_with_tablet')
    w.box(40, 5, 71, 43, 5, 71, 'barrel', facing='north')
    prop(w, 42, 6, 71, 'unboxed_package', 'north')
    # W2. Long tool shelves, cutting bench and cart.
    rack(w, 36, 4, 73, 81, 71)
    rack(w, 39, 4, 73, 76, 73)
    for x in range(39, 44):
        w.set(x, 5, 80, 'barrel', facing='north')
    w.set(40, 6, 80, 'grindstone', facing='north', face='floor')
    w.set(42, 6, 80, 'chipped_anvil')
    prop(w, 43, 5, 74, 'cart_red_concrete', 'west')
    prop(w, 37, 5, 79, 'foldable_ladder_yellow_concrete')
    # W3. Knee mills with overhead drives and chip trays.
    for z in (84, 89):
        w.box(36, 5, z, 37, 7, z+1, 'cyan_terracotta')
        w.box(38, 5, z, 39, 5, z+1, FRAME)
        w.box(37, 8, z, 38, 8, z+1, SILL)
        w.set(38, 7, z, 'end_rod', facing='down')
        w.set(38, 7, z+1, 'lever', facing='east', face='wall')
        w.set(39, 6, z, 'iron_trapdoor')
        w.set(43, 5, z, 'smithing_table')
        prop(w, 43, 6, z, 'desk_lamp_1', 'west')
    w.set(41, 5, 84, 'anvil')
    prop(w, 43, 5, 90, 'fire_extinguisher', 'north')
    # W4. Tyre bench, vertical wheel displays and a low steel alignment jig.
    for z in range(94, 101):
        w.set(36, 5, z, 'barrel', facing='east')
        if z % 2:
            prop(w, 36, 6, z, 'wheel_')
            prop(w, 36, 8, z, 'wheel')
        else:
            prop(w, 36, 6, z, 'package_0')
    for z in (94, 99):
        w.box(39, 5, z, 41, 5, z, 'polished_blackstone_slab', type='top')
        w.set(39, 6, z, 'anvil')
        prop(w, 41, 6, z, 'wheel_', 'north')
    prop(w, 43, 5, 95, 'cart_yellow_concrete', 'south')
    # W5. Sign-in counter, stores and seating by the south office.
    for z in (104, 117):
        rack(w, 36, 4, z, z+7, z)
    desk(w, 40, 4, 107, 'east')
    desk(w, 40, 4, 121, 'east', 'laptop')
    for z in range(112, 118):
        w.set(39, 5, z, 'stripped_dark_oak_wood')
    prop(w, 39, 6, 113, 'call_bell')
    prop(w, 39, 6, 115, 'monitor_with_keyboard_and_mouse', 'west', form=0)
    prop(w, 39, 6, 117, 'telephone_0')
    prop(w, 38, 5, 115, 'office_chair_gray_concrete')
    for z in (107, 108, 121, 122, 123):
        prop(w, 44, 5, z, 'chair_gray_concrete', 'west')
    prop(w, 44, 9, 109, 'round_clock_black_concrete', 'west')


def spruce(w):
    """Layered boughs, a cold spiral, point lights and a small luminous finial."""
    cx, cz = 55, 119
    rng = Random(36147)
    for dx in range(-3, 4):
        for dz in range(-3, 4):
            if hypot(dx, dz) < 3.35:
                w.set(cx+dx, 5, cz+dz, 'red_carpet')
    w.box(cx, 5, cz, cx, 19, cz, 'spruce_log')
    for y, radius in enumerate((4.9, 4.3, 3.8, 4.45, 3.8, 3.15, 3.83, 3.3,
                                2.58, 3.08, 2.55, 1.97, 2.16, 1.4, .8), start=6):
        for dx in range(-5, 6):
            for dz in range(-5, 6):
                r = hypot(dx, dz)
                a = atan2(dz, dx)
                edge = radius + .45*cos(a*7+y*.4) + .23*sin(a*13) + rng.uniform(-.25,.25)
                x, z = cx+dx, cz+dz
                if (not dx and not dz and y < 20) or r > edge or x < 51:
                    continue
                if r + 1.15 >= edge and rng.random() < .105:
                    w.set(x, y, z, rng.choice(('ochre_froglight', 'ochre_froglight',
                                              'gold_block', 'red_stained_glass')))
                else:
                    w.set(x, y, z, 'spruce_leaves', persistent=True)
    # Trace a single strand around the changing outline of the boughs.
    prev = None
    step = 0
    for i in range(281):
        t = i/280
        a = t*pi*6.8 + .3
        r = 5.3-4.2*t
        p = (max(51, cx+round(r*cos(a))), 7+round(t*12), cz+round(r*sin(a)))
        if p == prev:
            continue
        prev = p
        step += 1
        x, y, z = p
        w.set(x, y, z, 'sea_lantern' if step % 7 == 0 else 'light_blue_stained_glass')
        if step % 7 == 0 and y < 19:
            for u, v, face in ((0, 1, 'up'), (0, -1, 'down'), (1, 0, 'south'), (-1, 0, 'north')):
                if w.get(x, y+v, z+u) == 'minecraft:air':
                    w.set(x, y+v, z+u, 'end_rod', facing=face)
    w.set(cx, 20, cz, 'gold_block')
    w.set(cx, 21, cz, 'ochre_froglight')
    for dx, dy, dz, face in ((1,0,0,'east'), (-1,0,0,'west'), (0,1,0,'up'),
                             (0,0,1,'south'), (0,0,-1,'north')):
        w.set(cx+dx, 21+dy, cz+dz, 'end_rod', facing=face)
    for i, (dx, dz) in enumerate(((4,1),(4,-1),(4,2),(2,4),(1,5),(0,4),(-1,4),(-3,3),
                                  (4,-2),(3,-3),(2,-4),(1,-4),(-2,-4),(-3,-3),(4,0))):
        color = ('red', 'yellow', 'green', 'light_blue', 'purple', 'orange')[i % 6]
        size = 'small_' if i % 3 == 0 else ''
        bow = 'black' if i % 4 == 0 else 'white'
        prop(w, cx+dx, 5, cz+dz, f'{bow}_bow_{size}gift_box_{color}_concrete',
             'east' if i % 2 else 'north')


def build(w):
    end_block(w, 36, 54, False)
    end_block(w, 126, 148, True)
    furnish_wings(w)
    corridor(w)
    workshop_tools(w)
    spruce(w)
    # A few pieces of ground equipment parked clear of the central work apron.
    for x, z, color, face in ((52, 61, 'gray', 'north'), (53, 81, 'red', 'west'),
                              (52, 103, 'yellow', 'south'), (51, 144, 'gray', 'east')):
        prop(w, x, 5, z, 'cart_'+color+'_concrete', face)
        prop(w, x+1, 5, z+1, 'unboxed_package' if color == 'red' else 'package_0')
    for x, z in ((51, 40), (53, 131), (52, 143), (53, 143)):
        w.set(x, 5, z, 'barrel', facing='up')
        prop(w, x, 6, z, 'package_0')
    prop(w, 51, 5, 71, 'foldable_ladder_gray_concrete')
