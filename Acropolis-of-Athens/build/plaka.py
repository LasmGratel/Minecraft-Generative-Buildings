"""Athenian market lanes. Positions are in site coordinates, y is the walking surface."""
from math import hypot
from random import Random

R='rechiseled:'
Y='yuushya:'
MARBLE='smooth_quartz'
CREAM='smooth_sandstone'
PEACH='white_terracotta'
ROSE='pink_terracotta'
SAFFRON='yellow_terracotta'
WHITE='white_concrete'
ALMOND='bone_block'
SHADOW='polished_tuff'
TRIM='calcite'
RED='red_terracotta'
BRICK='bricks'
TEAL='dark_prismarine'
OCHRE='ochre_froglight'
BEAM='stripped_dark_oak_log'
WOOD=R+'spruce_planks_flooring'
OAK=R+'oak_planks_flooring'
PARQUET=R+'birch_planks_woven'
STONE=R+'andesite_paving'
SAND=R+'sandstone_tiles'
PAVERS=R+'quartz_block_brick_paving'
MOSAIC=R+'quartz_block_diagonal_tiles'
GOLD='gold_block'
N,S,E,W='north','south','east','west'
OPP={N:S,S:N,E:W,W:E}
AX={N:(0,-1),S:(0,1),E:(1,0),W:(-1,0)}


def sign(w,x,y,z,f,*txt):
    w.sign(x,y,z,f,list(txt),wood='dark_oak',color='white',glow=True)


def model(w,x,y,z,b,face=S,**p):
    if b in ('books','clothes_showcase','goods_shelf_jam','goods_shelf_books',
             'goods_shelf_mug','goods_shelf_plate','goods_shelf_glass') or (b.startswith('painting_') and b!='painting_11'):
        p.setdefault('form',0)
    w.set(x,y,z,Y+b,facing=face,**p)


def light(w,x,y,z,n=1):
    w.box(x,y,z,x,y-n+1,z,'chain')
    w.set(x,y-n,z,'lantern',hanging=True)


def cap(w,x,y,z,tree='orange'):
    """Olives have a forked crown, cypresses have a narrow upright habit."""
    rng=Random(x*10000+z)
    slim=tree=='cypress'
    h=rng.randint(8,12) if slim else rng.randint(4,6)
    w.set(x,y,z,'rooted_dirt')
    w.box(x,y+1,z,x,y+h,z,'spruce_log' if slim else 'oak_log')
    if slim:
        for i in range(2,h+3):
            radius=1.5 if i<h-1 else 1 if i<=h else 0
            for dx in (-1,0,1):
                for dz in (-1,0,1):
                    if hypot(dx,dz)<=radius and (dx or dz or i>h):
                        w.set(x+dx,y+i,z+dz,'spruce_leaves',persistent=True)
    else:
        for dx,dz in ((1,1),(-1,1),(-1,-1),(1,-1)):
            w.set(x+dx,y+h-1,z,'oak_log',axis='x')
            w.set(x+dx,y+h-1,z+dz,'oak_log',axis='z')
        for dx in range(-3,4):
            for dz in range(-3,4):
                for dh in range(-2,4):
                    q=dx*dx+dz*dz+(dh-.5)**2*1.35
                    if q>rng.uniform(8.5,13) or w.get(x+dx,y+h+dh,z+dz)!='minecraft:air':
                        continue
                    leaf=('azalea_leaves' if rng.random()<.54 else 'oak_leaves')
                    if tree=='olive':
                        leaf='birch_leaves' if rng.random()<.5 else 'oak_leaves'
                    elif rng.random()<.11 and q>6:
                        w.set(x+dx,y+h+dh,z+dz,'orange_terracotta')
                        continue
                    w.set(x+dx,y+h+dh,z+dz,leaf,persistent=True)
    for dx,dz in AX.values():
        if w.get(x+dx,y+1,z+dz)=='minecraft:air':
            w.set(x+dx,y,z+dz,'moss_block')
            w.set(x+dx,y+1,z+dz,'smooth_sandstone_slab')


def rails(w,x,y,z,X,Z):
    """Straight iron balustrades, with horizontal connections explicitly saved."""
    fields={'north':True,'south':True} if x==X else {'east':True,'west':True}
    w.box(x,y,z,X,y,Z,'iron_bars',**fields)


def dress(w,x,y,z,face,goods):
    if goods=='decorated_pot':
        w.set(x,y,z,'decorated_pot',facing=face)
    elif goods=='lantern':
        w.set(x,y,z,'lantern')
    else:
        model(w,x,y,z,goods,face)


def bistro(w,x,y,z,tone,umbrella=False):
    w.set(x,y+1,z,'oak_slab',type='top')
    model(w,x,y+2,z,'small_coffee')
    for delta,f in ((1,W),(-1,E)):
        model(w,x+delta,y+1,z,'chair_'+tone+'_concrete',f)
    if umbrella:
        w.box(x,y+1,z+1,x,y+3,z+1,'dark_oak_fence')
        for dx in range(-2,3):
            for dz in range(-2,3):
                if abs(dx)+abs(dz)>3:
                    continue
                level=4 if max(abs(dx),abs(dz))<=1 else 3
                w.set(x+dx,y+level,z+1+dz,('white' if dx*dz else tone)+'_wool')
        w.set(x,y+5,z+1,'birch_slab')


def garden(w,x,y,z,X,Z):
    """Shaded trellis with unruly flowering vines, and a table underneath."""
    for i in (x,X):
        for k in (z,Z):
            w.box(i,y+1,k,i,y+4,k,'dark_oak_fence')
        w.box(i,y+5,z,i,y+5,Z,BEAM,axis='z')
    for k in range(z,Z+1,2):
        w.box(x,y+5,k,X,y+5,k,'spruce_slab',type='top')
    rng=Random(x*1000+z)
    for i in range(x,X+1):
        for k in range(z,Z+1):
            edge=i in (x,X) or k in (z,Z)
            if rng.random()<(.9 if edge else .45):
                w.set(i,y+6,k,'flowering_azalea_leaves' if rng.random()<.5 else 'azalea_leaves',persistent=True)
            if edge and rng.random()<.27 and i not in (x,X):
                w.set(i,y+4,k,'cherry_leaves',persistent=True)
    cx=(x+X)//2
    cz=(z+Z)//2
    w.box(cx-1,y+1,cz,cx+1,y+1,cz,'spruce_slab',type='top')
    model(w,cx,y+2,cz,'potted_lycoris')
    for i in (-1,1):
        model(w,cx+i,y+2,cz,'small_coffee')
        model(w,cx+i,y+1,cz+1,'chair_blue_concrete',N)
        model(w,cx+i,y+1,cz-1,'chair_blue_concrete',S)
    w.set(cx,y+5,cz,BEAM)
    w.set(cx,y+4,cz,'lantern',hanging=True)


# Merchandise is arranged around a shop-specific counter. Shop names are fictional.
SHOPS={
    'cafe':('Καφές','巷口咖啡',('coffee_machine','mug','small_coffee','croissant','chocolate_cake')),
    'book':('Βιβλία','旧书与明信片',('books','magazine_shelf','books','potted_fern','books')),
    'pot':('Κεραμικά','陶器工坊',('porcelain_vase','decorated_pot','gold_vase','potted_cactus','decorated_pot')),
    'olive':('Ελιά','橄榄杂货铺',('bottles','goods_shelf_jam','bottle','basket_green_wool','goods_shelf_glass')),
    'art':('Τέχνη','画室',('potted_yuuca','pigment_bucket','books','painter_gift_box','porcelain_vase')),
    'bread':('Ψωμί','街角烘焙坊',('bread_with_egg','croissant','chocolate_cake','pudding','croissant')),
    'music':('Μουσική','黑胶唱片行',('vinyl_record_red','vinyl_record_player','vinyl_record_yellow','books','vinyl_record_cyan')),
    'flower':('Άνθη','花铺',('potted_lycoris','potted_flower_basket','potted_bamboo','potted_sunflower','potted_blue_orchid')),
    'cloth':('Λινό','亚麻与手作',('basket_blue_wool','clothes_showcase','basket_orange_wool','clothes_showcase','basket_white_wool')),
    'wine':('Κρασί','葡萄酒小馆',('bottles','bottle','mug','goods_shelf_wine','bottles')),
    'ice':('Παγωτό','手工冰淇淋',('ice_cream_cup','pudding','strawberry_milk','chocolate_milk','small_coffee')),
    'meal':('Ταβέρνα','家常小馆',('beef_plate','bottles','bread_with_egg','piled_plate','pizza')),
}

# (west, north, east, south, front, levels, colour, roof, goods)
# Roof types 0 and 1 are pitched along different spines, 2 hipped, 3 a planted terrace.
HOUSES=[
    (105,11,121,24,S,2,CREAM,2,'pot'),
    (126,12,142,24,S,3,PEACH,0,'book'),
    (104,31,119,43,S,2,ROSE,0,'cafe'),
    (123,30,142,42,S,2,WHITE,3,'olive'),
    (65,58,81,71,N,2,PEACH,1,'bread'),
    (85,59,103,71,N,3,CREAM,2,'music'),
    (109,58,123,71,N,2,WHITE,3,'flower'),
    (128,58,142,73,N,2,SAFFRON,1,'meal'),
    (65,78,82,90,S,2,WHITE,2,'cloth'),
    (87,77,102,90,S,2,PEACH,0,'art'),
    (125,78,141,90,S,3,CREAM,2,'wine'),
    (270,11,286,23,S,2,WHITE,3,'flower'),
    (291,12,307,24,S,2,SAFFRON,1,'pot'),
    (312,11,329,24,S,3,CREAM,2,'book'),
    (333,12,347,25,S,2,PEACH,1,'cloth'),
    (270,30,287,43,S,3,PEACH,0,'music'),
    (292,31,306,43,S,2,WHITE,2,'ice'),
    (328,30,346,43,S,2,ROSE,1,'cafe'),
    (271,58,289,71,N,2,CREAM,2,'meal'),
    (294,58,309,72,N,2,ROSE,1,'art'),
    (314,59,330,71,N,3,WHITE,2,'olive'),
    (334,58,347,71,N,2,CREAM,0,'bread'),
    (270,77,288,90,S,2,PEACH,3,'cafe'),
    (311,77,328,90,S,2,SAFFRON,0,'wine'),
    (332,78,347,90,S,2,WHITE,2,'book'),
]


def roof(w,x,z,X,Z,y,kind,seed):
    """Sun-bleached clay roofs. Each second course is a half tile above the previous one."""
    if kind==3:
        for a,b,c,d in ((x,z,X,z),(x,Z,X,Z),(x,z,x,Z),(X,z,X,Z)):
            rails(w,a,y+1,b,c,d)
        for xx in (x,X):
            for zz in (z,Z):
                w.set(xx,y+1,zz,CREAM)
                w.set(xx,y+2,zz,'lantern')
        garden(w,x+6,y,z+2,X-2,Z-2)
        for zz in (z+2,Z-2):
            model(w,X-1,y+1,zz,'potted_tall_oak',W)
        return
    main,slab,edge=((BRICK,'brick_slab','terracotta'),
                    ('waxed_cut_copper','waxed_cut_copper_slab',BRICK),
                    ('red_sandstone','red_sandstone_slab','orange_terracotta'),
                    ('granite','granite_slab',BRICK))[seed%4]
    for i in range(x-1,X+2):
        for k in range(z-1,Z+2):
            du=min(i-x+1,X+1-i)
            dv=min(k-z+1,Z+1-k)
            n=(dv,du,min(du,dv))[kind]
            e=y+1+n//2
            if du==0 or dv==0:
                w.box(i,y,k,i,e-1,k,CREAM)
            if n%2==0:
                w.set(i,e,k,slab)
            else:
                w.set(i,e,k,main if (i*3+k*5+seed)%13 else edge)
            if n>0 and (du==1 or dv==1) and e>y+1:
                w.box(i,y+1,k,i,e-1,k,CREAM)
            if n==0:
                w.set(i,y,k,'smooth_sandstone_slab',type='top')
    a,b=(x+X)//2,(z+Z)//2
    if kind==0:
        peak=y+1+(b-z+1)//2
        w.box(x-1,peak,b,X+1,peak,b,edge)
    if kind==1:
        peak=y+1+(a-x+1)//2
        w.box(a,peak,z-1,a,peak,Z+1,edge)
    if seed%3!=1:
        h=y+4+(seed%2)
        w.box(X-3,y+1,z+3,X-2,h,z+3,PEACH)
        w.box(X-3,h+1,z+3,X-2,h+1,z+3,'brick_slab')


def shop(w,x,z,X,Z,front,kind,seed):
    a=(x+X)//2
    d=1 if front==N else -1
    back=Z if front==N else z
    def zz(i):
        return back-d*i
    label,cn,stock=SHOPS[kind]
    # Presentation wall and a counter, leaving a gap for the shopkeeper.
    w.box(x+5,6,zz(1),X-2,6,zz(1),BEAM,axis='x')
    w.box(x+5,9,zz(1),X-2,9,zz(1),'spruce_slab',type='top')
    for i in range(x+5,X-1):
        if kind=='book':
            w.box(i,6,zz(1),i,8,zz(1),'bookshelf')
        elif kind in ('meal','bread') and i%3==0:
            w.set(i,6,zz(1),'smoker',facing=front)
            model(w,i,7,zz(1),'electric_steamer',front)
        elif kind=='cloth':
            model(w,i,8,zz(1),'mounted_clothes_'+str((i+seed)%16),front)
        elif kind=='art':
            model(w,i,8,zz(1),'painting_'+str(i%12),front)
        elif kind=='flower':
            model(w,i,7,zz(1),'potted_tall_maple' if i%2 else 'potted_tall_sakura',front)
        elif i%3:
            dress(w,i,7,zz(1),front,stock[(i+seed)%len(stock)])
        else:
            w.box(i,6,zz(1),i,8,zz(1),'barrel',facing=front)
    if kind not in ('book','flower'):
        w.box(a-1,6,zz(4),X-2,6,zz(4),('stripped_spruce_log' if seed%2 else TEAL))
        for i,k in enumerate(range(a-1,X-1)):
            dress(w,k,7,zz(4),front,stock[i%5])
        if kind in ('wine','ice','cafe','meal','bread'):
            for k in range(a,X-1,2):
                model(w,k,6,zz(5),'bar_stool_raw_spruce_wood',OPP[front])
    else:
        for k in (x+5,X-3):
            w.box(k,6,zz(3),k,6,zz(5),BEAM,axis='z')
            for i in range(3,6):
                if kind=='book':
                    w.box(k,6,zz(i),k,8,zz(i),'bookshelf')
                else:
                    dress(w,k,7,zz(i),front,stock[i%5])
        if kind=='book':
            w.set(a,6,zz(3),'lectern',facing=front)
    c=zz(Z-z-3)
    if kind in ('cafe','meal','wine','ice','bread'):
        bistro(w,X-3,5,c,'blue')
        if a-x>7:
            bistro(w,x+4,5,c,'orange')
    elif kind=='art':
        for i in (0,2):
            model(w,X-2-i,6,c,'easel_with_canvas',front)
        model(w,X-3,6,c+d,'easel',front)
    elif kind=='music':
        model(w,X-2,6,c,'electric_piano',W)
        model(w,X-3,6,c,'bar_stool_raw_birch_wood',E)
        model(w,X-4,6,c,'guitar',front)
    elif kind=='book':
        model(w,X-2,6,c,'cushion_armchair_cyan_wool',W)
        model(w,X-4,6,c,'magazine_shelf',front)
    else:
        w.box(X-4,6,c,X-2,6,c,'spruce_slab',type='top')
        for i,k in enumerate(range(X-4,X-1)):
            dress(w,k,7,c,front,stock[(i+seed)%5])
    model(w,X-1,6,zz(2),'potted_yuuca',front)
    w.box(a-1,5,c,a+1,5,c-d*2,MOSAIC)
    w.box(a,5,c,a,5,c-d*2,TEAL)
    light(w,a,10,zz(3))
    light(w,a,10,c)
    light(w,x+5,10,zz(5))
    light(w,X-2,10,zz(6))


def residential(w,x,z,X,Z,y,seed,kind):
    a=(x+X)//2
    tone=('blue','cyan','orange','green','red','light_blue')[seed%6]
    w.box(a-1,y+1,z+4,a+2,y+1,Z-4,tone+'_carpet')
    w.box(a,y+1,z+4,a+1,y+1,Z-4,'white_carpet')
    # Bed niche behind a half-height screen, an adjacent table, and a wardrobe.
    w.box(X-1,y+1,z+1,X-1,y+2,z+5,BEAM)
    for k in ((2,3) if seed%3 else (3,)):
        w.set(X-2,y+1,z+k,tone+'_bed',part='head',facing=E)
        w.set(X-3,y+1,z+k,tone+'_bed',part='foot',facing=E)
    w.set(X-2,y+1,z+4,'barrel',facing=W)
    w.set(X-2,y+2,z+4,'lantern')
    w.box(X-4,y+1,z+5,X-1,y+2,z+5,'bookshelf')
    w.box(X-5,y+1,z+1,X-4,y+3,z+1,'barrel',facing=S)
    model(w,X-3,y+3,z+5,'potted_fern')
    # Writing or studio desk and a small cooktop.
    w.box(X-1,y+1,Z-5,X-1,y+1,Z-1,'oak_slab',type='top')
    w.set(X-1,y+1,Z-5,'barrel',facing=W)
    model(w,X-1,y+2,Z-5,'desk_lamp_1',W)
    model(w,X-1,y+2,Z-3,'books' if seed%2 else 'laptop',W,form=0)
    model(w,X-2,y+1,Z-3,'chair_raw_oak_wood',E)
    model(w,X-1,y+2,Z-1,'potted_red_tulip',W)
    w.box(x+4,y+1,z+1,x+6,y+1,z+1,CREAM)
    model(w,x+4,y+1,z+1,'sink')
    model(w,x+5,y+2,z+1,'bottles')
    w.set(x+6,y+1,z+1,'smoker',facing=S)
    w.box(x+4,y+4,z+1,x+6,y+4,z+1,'barrel',facing=S)
    if kind=='music':
        model(w,x+5,y+1,Z-3,'guitar')
        model(w,x+5,y+1,Z-2,'electric_piano',E)
    elif kind=='art':
        model(w,x+5,y+1,Z-3,'easel_with_canvas',E)
    else:
        model(w,x+5,y+1,Z-3,'cushion_armchair_'+tone+'_wool',E)
        w.set(x+5,y+1,Z-2,'bookshelf')
        model(w,x+5,y+2,Z-2,'small_coffee')
    for xx,zz in ((a,z+3),(a,Z-3),(X-3,z+6)):
        light(w,xx,y+5,zz)


def shutter(w,x,y,z,f,wood):
    w.box(x,y,z,x,y+2,z,wood+'_trapdoor',facing=f,open=True,half='bottom')


def house(w,record,seed):
    x,z,X,Z,front,levels,color,kind,goods=record
    a=(x+X)//2
    dz=1 if front==S else -1
    door=Z if front==S else z
    top=5+6*levels
    shutterwood=('warped','dark_oak','acacia','mangrove','spruce')[seed%5]
    stripe=('blue','green','red','cyan','orange','brown')[seed%6]
    w.box(x,5,z,X,5,Z,PARQUET if seed%2 else SAND)
    for y in range(11,top+1,6):
        w.box(x,y,z,X,y,Z,OAK if y<top else SAND)
    for y in range(5,top,6):
        detail=CREAM if color in (WHITE,ROSE) else MARBLE
        # Return walls, corner quoins and separate belts at each floor.
        for xi in (x,X):
            w.box(xi,y+1,z,xi,y+5,Z,color)
            w.box(xi,y+6,z,xi,y+6,Z,detail)
            for k in (z+3,Z-3):
                w.box(xi,y+2,k-1,xi,y+4,k,'gray_stained_glass')
                w.box(xi,y+1,k-1,xi,y+1,k,detail)
            for k in (z,Z):
                w.box(xi,y+1,k,xi,y+5,k,detail)
        for k,face,step in ((z,N,-1),(Z,S,1)):
            w.box(x+1,y+1,k,X-1,y+5,k,color)
            w.box(x+1,y+6,k,X-1,y+6,k,detail)
            if y==5:
                w.box(x+1,y+1,k,X-1,y+1,k,SAND)
            for center in (x+3,X-3):
                size=2 if k==door and y==5 else 1
                w.box(center-1,y+2,k,center+size-1,y+4,k,'gray_stained_glass' if seed%2 else 'light_gray_stained_glass')
                w.box(center-1,y+1,k+step,center+size-1,y+1,k+step,'smooth_quartz_slab',type='top')
                w.box(center-1,y+5,k+step,center+size-1,y+5,k+step,'smooth_quartz_slab')
                for xx in (center-2,center+size):
                    shutter(w,xx,y+2,k+step,face,shutterwood)
                if y==5 or (center+y)%3==0:
                    model(w,center,y+2,k+step,'potted_flower_basket' if seed%2 else 'potted_red_tulip',face)
            if k!=door:
                w.box(a,y+2,k,a+1,y+4,k,'gray_stained_glass')
                w.box(a,y+1,k,a+1,y+1,k,detail)
                continue
            # The openings are intentionally unglazed at the centre.
            w.box(a-1,y+1,k,a+1,y+4,k,BEAM)
            w.air(a-1,y+1,k,a+1,y+3,k)
            w.set(a,y+4,k,OCHRE)
            if y==5:
                for xx in range(x+1,X):
                    fabric=('white' if ((xx-x)//2)%2 else stripe)+'_wool'
                    w.set(xx,y+5,k+step,fabric)
                    w.set(xx,y+4,k+2*step,fabric)
                    w.set(xx,y+4,k+step,fabric)
                sign(w,a,y+4,k+3*step,face,*SHOPS[goods][:2])
                for xx in (a-2,a+2):
                    w.set(xx,y+3,k+2*step,'lantern',hanging=True)
            else:
                span=3 if seed%3 else a-x-1
                w.box(a-span,y,k+step,a+span,y,k+2*step,detail)
                rails(w,a-span,y+1,k+2*step,a+span,k+2*step)
                for xx in (a-span,a+span):
                    w.set(xx,y+1,k+2*step,detail)
                    w.set(xx,y+2,k+2*step,'potted_flowering_azalea_bush')
                    w.set(xx,y+1,k+step,detail)
                if seed%3==0:
                    model(w,a+2,y+1,k+step,'chair_raw_birch_wood',face)
        if y>5:
            residential(w,x,z,X,Z,y,seed+y,goods)
    shop(w,x,z,X,Z,front,goods,seed)
    roof(w,x,z,X,Z,top,kind,seed)
    # All levels including the roof terrace are reached by fixed straight stairs.
    for y in range(5,top if kind==3 else top-6,6):
        rise=z+3
        w.air(x+1,y+6,rise+1,x+2,y+6,rise+5)
        w.box(x+3,y+1,rise,x+3,y+5,rise+5,color)
        w.box(x+3,y+3,rise+1,x+3,y+4,rise+4,'white_stained_glass')
        w.set(x+3,y+3,rise,OCHRE)
        w.set(x+3,y+5,rise+5,OCHRE)
        for i in range(6):
            if i:
                w.box(x+1,y+i,rise+i,x+2,y+i,rise+i,WOOD)
            w.box(x+1,y+1+i,rise+i,x+2,y+1+i,rise+i,'spruce_stairs',facing=S)
        if (kind!=3 and y+12==top) or (kind==3 and y+6==top):
            rails(w,x+3,y+7,rise,x+3,rise+5)
            rails(w,x+1,y+7,rise,x+2,rise)


def cross(w,x,y,z,wide=True):
    w.box(x,y,z,x,y+(4 if wide else 3),z,GOLD)
    w.box(x-1,y+2,z,x+1,y+2,z,GOLD)
    if wide:
        w.box(x,y+2,z-1,x,y+2,z+1,GOLD)


def cupola(w,x,z,y,radii,major=False):
    """Red tile courses on an open drum, with raised radial ribs and a gilt cross."""
    for j,r in enumerate(radii):
        bound=int(r+1)
        next_r=radii[j+1] if j<len(radii)-1 else 0
        for i in range(-bound,bound+1):
            for k in range(-bound,bound+1):
                length=hypot(i,k)
                if length>r+.35 or length<min(r-.95,next_r-.35):
                    continue
                rib=abs(i)==abs(k) or not i or not k
                block=RED if rib else ('waxed_cut_copper' if (i+k+j)%7==0 else BRICK)
                if major and j>1 and not rib and (i+2*k)%6==0:
                    block='terracotta'
                w.set(x+i,y+j,z+k,block)
                if rib and length>1 and major:
                    w.set(x+i,y+j+1,z+k,'brick_slab')
    top=y+len(radii)
    w.set(x,top,z,'chiseled_quartz_block')
    cross(w,x,top+1,z,major)


def belfry(w):
    x,z=70,17
    w.box(x-2,5,z-2,x+2,5,z+2,CREAM)
    for i in (-2,2):
        for j in (-2,2):
            w.box(x+i,6,z+j,x+i,21,z+j,MARBLE)
            for y in (6,12,17,21):
                w.set(x+i,y,z+j,BRICK)
    for y in (12,17,21):
        w.box(x-2,y,z-2,x+2,y,z+2,CREAM)
        for k in (-3,3):
            w.box(x-2,y,z+k,x+2,y,z+k,'brick_slab',type='top')
            w.box(x+k,y,z-2,x+k,y,z+2,'brick_slab',type='top')
    for y in (11,16,20):
        for i in (-2,2):
            for j in (-1,1):
                w.set(x+i,y,z+j,MARBLE)
                w.set(x+j,y,z+i,MARBLE)
        w.set(x,y,z,'bell',attachment='ceiling',facing=S)
    cupola(w,x,z,22,[3,2.4,1.5,.7])
    w.set(x,6,z,'chiseled_quartz_block')
    w.set(x,7,z,'lantern')


def church(w):
    # Cross-in-square with a semicircular eastern apse.
    cx,cz=83,28
    pts=set()
    for i in range(-14,18):
        for k in range(-13,14):
            if ((abs(i)<=13 and abs(k)<=10) or (abs(i)<=7 and abs(k)<=13)
                    or (-14<=i<=12 and abs(k)<=7) or (i>=11 and hypot(i-11,k)<=6)):
                pts.add((i,k))
    for i,k in pts:
        a,b=abs(i),abs(k)
        x,z=cx+i,cz+k
        distance=hypot(i,k)
        edge=any((i+di,k+dk) not in pts for di,dk in AX.values())
        mot=R+'sandstone_brick_paving' if (i+k)%2 else SAND
        if distance<6.2:
            mot=TEAL if 4.7<distance<5.7 else MOSAIC
            if abs(i)==abs(k) or i*k==0:
                mot='yellow_terracotta' if distance>2 else RED
        elif a<=1 or b<=1:
            mot='red_wool' if min(a,b)==0 else 'red_terracotta'
        w.set(x,5,z,mot)
        arm=min(a,b)
        h=19 if arm<=3 else 18 if arm<=5 else 17 if arm<=7 else 14
        if i>11 and b<=6:
            h=15 if hypot(i-11,k)>4 else 16
        if edge:
            w.box(x,6,z,x,h-1,z,CREAM)
            w.box(x,6,z,x,7,z,R+'sandstone_bricks')
            w.set(x,12,z,BRICK)
            w.set(x,h-2,z,PEACH)
            w.set(x,h-1,z,MARBLE)
            # Narrow lancets alternate between amber and opaque glass.
            if (a in (3,5,9,11) and b>=10) or (b in (3,5,8) and a>=12):
                w.box(x,9,z,x,12,z,'brown_stained_glass')
                w.set(x,13,z,'yellow_stained_glass')
                w.set(x,8,z,MARBLE)
                w.set(x,14,z,BRICK)
            if i>=15 and b in (0,3):
                w.box(x,8,z,x,12,z,'yellow_stained_glass')
                w.set(x,13,z,BRICK)
        if distance>=5.6:
            w.set(x,h,z,BRICK if (x*z)%7 else 'terracotta')
            w.set(x,h-1,z,PEACH)
            # Fill the changes of height at the break between two pitched roofs.
            if arm in (3,5,7):
                w.box(x,h-3 if arm==7 else h-1,z,x,h-1,z,CREAM)
            if arm in (0,4,6) or i>11 and b==3:
                w.set(x,h+1,z,'brick_slab')
            if arm==8 and a<12:
                w.set(x,h+1,z,'brick_slab')
    # Close the clerestory where the high roof steps down to the apse.
    for k in range(-6,7):
        hi=18 if abs(k)<=3 else 17 if abs(k)<=5 else 16
        w.box(94,16,cz+k,94,hi,cz+k,CREAM)
        if abs(k) in (0,2,4):
            w.set(94,17,cz+k,'yellow_stained_glass')
    # The east icon screen and altar stand beyond the four piers of the crossing.
    for x,z in ((77,22),(77,34),(89,22),(89,34)):
        w.box(x,6,z,x,17,z,'quartz_pillar')
        w.box(x-1,6,z-1,x+1,6,z+1,CREAM)
        w.box(x-1,15,z-1,x+1,15,z+1,CREAM)
        w.box(x-1,16,z-1,x+1,16,z+1,MARBLE)
        w.set(x,7,z,GOLD)
        w.set(x,14,z,GOLD)
        for dx,dz in AX.values():
            w.set(x+dx,14,z+dz,'lantern',hanging=True)
    for i in range(-6,7):
        low=17-int((abs(i)/6)**2*4)
        for k in (-6,6):
            w.box(cx+i,low,cz+k,cx+i,18,cz+k,CREAM)
            w.box(cx+k,low,cz+i,cx+k,18,cz+i,CREAM)
            w.set(cx+i,low,cz+k,BRICK)
            w.set(cx+k,low,cz+i,BRICK)
    # Octagonal drum with light-filled arched windows and red masonry pilasters.
    for i in range(-7,8):
        for k in range(-7,8):
            a,b=sorted((abs(i),abs(k)))
            if b>7 or a+b>10 or (b<7 and a+b<9):
                continue
            x,z=cx+i,cz+k
            w.box(x,18,z,x,25,z,PEACH)
            w.set(x,18,z,BRICK)
            w.set(x,19,z,MARBLE)
            w.set(x,24,z,BRICK)
            w.set(x,25,z,RED)
            if a in (0,2) or a==5:
                w.box(x,20,z,x,23,z,'light_blue_stained_glass')
                w.set(x,20,z,'yellow_stained_glass')
                w.set(x,23,z,'honeycomb_block')
            elif a==3:
                w.box(x,20,z,x,23,z,BRICK)
            elif a==1:
                w.set(x,24,z,OCHRE)
    cupola(w,cx,cz,26,[7.8,7.3,6.8,5.8,4.4,2.9,1.2],True)
    # Chandelier, with eight hanging lanterns and a gilded circular brace.
    w.box(cx,17,cz,cx,32,cz,'chain')
    for dx,dz in ((3,0),(2,2),(0,3),(-2,2),(-3,0),(-2,-2),(0,-3),(2,-2)):
        w.line((cx,17,cz),(cx+dx,15,cz+dz),'chain')
        w.set(cx+dx,14,cz+dz,GOLD)
        w.set(cx+dx,13,cz+dz,'lantern',hanging=True)
    w.set(cx,16,cz,OCHRE)
    for k in range(-7,8):
        if abs(k)<=1:
            continue
        w.box(92,6,cz+k,92,11,cz+k,BEAM)
        w.set(92,6,cz+k,BRICK)
        if k%2:
            w.box(92,7,cz+k,92,10,cz+k,GOLD)
            w.box(92,8,cz+k,92,9,cz+k,'blue_terracotta')
            w.set(92,10,cz+k,OCHRE)
        else:
            w.box(92,7,cz+k,92,10,cz+k,RED)
    w.box(92,11,21,92,11,35,GOLD)
    w.box(92,12,21,92,12,35,BEAM,axis='z')
    w.box(92,8,28,92,11,28,GOLD)
    w.box(92,10,27,92,10,29,GOLD)
    w.box(96,6,26,96,6,30,MARBLE)
    for k in (26,30):
        w.set(96,7,k,'white_candle',lit=True,candles=4)
    w.set(95,6,28,'lectern',facing=W)
    for x in (72,74,76,80,85,87):
        for k in (23,30):
            w.box(x,6,k,x,6,k+3,'dark_oak_stairs',facing=W)
    for x in (79,87):
        for z in (18,37):
            w.box(x,6,z,x,6,z+1,'spruce_stairs',facing=W)
    for x,z in ((73,20),(73,36),(79,17),(87,17),(79,39),(87,39),(93,23),(93,33)):
        w.set(x,6,z,'chiseled_sandstone')
        w.set(x,7,z,'yellow_candle',lit=True,candles=4)
    # South and west porticoes, with semicircular arches.
    for face in (S,W):
        def place(i,j,y,block,**states):
            x,z=(cx+i,41+j) if face==S else (69-j,cz+i)
            w.set(x,y,z,block,**states)
        for i in range(-6,7):
            for j in range(1,4):
                place(i,j,5,MOSAIC)
                place(i,j,13,CREAM)
                place(i,j,14,BRICK)
                if abs(i)<=4:
                    place(i,j,15,'brick_slab')
            for y in range(6,13):
                if abs(i)<=2 and y<=11-abs(i):
                    place(i,0,y,'air')
                if abs(i) in (3,6):
                    place(i,3,y,'quartz_pillar')
                    place(i,0,y,PEACH)
                if y==12 and abs(i)>=1:
                    place(i,3,y,MARBLE)
                if y==11 and abs(i)==2:
                    place(i,3,y,MARBLE)
            if abs(i) in (3,6):
                place(i,3,6,BRICK)
                place(i,3,12,BRICK)
            if i in (-4,0,4):
                place(i,2,12,'lantern',hanging=True)
    sign(w,80,8,45,S,'圣光堂','Ναός')
    sign(w,65,8,25,W,'圣光堂','Ναός')
    belfry(w)


def paving(w):
    for x,X in ((59,145),(267,351)):
        w.box(x,5,9,X,5,104,STONE)
        for z0,z1 in ((9,45),(56,92),(101,104)):
            w.box(x,5,z0,X,5,z1,R+'diorite_paving')
        for z0,z1 in ((47,54),(94,100)):
            w.box(x,5,z0,X,5,z1,R+'andesite_brick_paving')
            for z in (z0,z1):
                w.box(x,5,z,X,5,z,CREAM)
            for i in range(x+3,X-2,8):
                for z in (z0+1,z1-1):
                    w.set(i,5,z,R+'granite_paving')
                    w.set(i+1,5,z,WHITE)
        for z in (10,28,75,102):
            w.box(x,5,z,X,5,z,STONE)
    for x in (61,102,144,268,310,349):
        for start,end in ((10,46),(55,93),(101,104)):
            w.box(x,5,start,x,5,end,SAND)
    for x,z,X,Z in ((63,11,101,45),(105,77,122,92),(310,29,326,45),(291,77,308,92)):
        w.box(x,5,z,X,5,Z,SAND)
        w.box(x+1,5,z+1,X-1,5,Z-1,PAVERS)
        for xx in range(x+2,X-1,3):
            for zz in (z+2,Z-2):
                w.set(xx,5,zz,R+'granite_squares')


def fountain(w,x,z):
    for i in range(-4,5):
        for j in range(-4,5):
            r=hypot(i,j)
            if r>4.35:
                continue
            w.set(x+i,5,z+j,TEAL if (i+j)%3 else 'sea_lantern')
            if r<3.35:
                w.set(x+i,6,z+j,'water',level=0)
            else:
                w.set(x+i,6,z+j,CREAM)
                w.set(x+i,7,z+j,'smooth_quartz_slab')
    w.box(x,6,z,x,9,z,'quartz_pillar')
    w.set(x,10,z,'chiseled_quartz_block')
    w.set(x,11,z,'lantern')
    for dx,dz in AX.values():
        w.set(x+dx,8,z+dz,'smooth_quartz_slab',type='top')
        w.set(x+dx,9,z+dz,'light_blue_stained_glass')
        w.set(x+dx*2,8,z+dz*2,'light_blue_stained_glass')
        w.set(x+dx*2,7,z+dz*2,'light_blue_stained_glass')


def street(w):
    garden(w,108,5,80,118,87)
    garden(w,313,5,32,322,39)
    fountain(w,300,84)
    for x,z,c in ((109,90,'blue'),(118,90,'orange'),(315,43,'green'),(322,43,'blue'),
                  (292,82,'cyan'),(307,85,'orange'),(71,40,'red'),(94,41,'blue')):
        bistro(w,x,5,z,c,True)
    for x,z,kind in (
        (64,16,'olive'),(64,36,'orange'),(76,13,'cypress'),(91,13,'cypress'),
        (98,15,'olive'),(99,40,'orange'),(102,21,'cypress'),(102,34,'cypress'),
        (121,35,'cypress'),(123,17,'cypress'),(143,27,'cypress'),
        (63,64,'cypress'),(83,62,'cypress'),(105,65,'olive'),(126,65,'cypress'),
        (83,75,'orange'),(113,75,'olive'),(143,76,'cypress'),(84,84,'cypress'),
        (105,85,'cypress'),(121,82,'olive'),(122,90,'cypress'),
        (289,18,'cypress'),(309,17,'cypress'),(331,19,'cypress'),(308,27,'orange'),
        (289,34,'cypress'),(310,36,'cypress'),(325,33,'orange'),(325,42,'cypress'),
        (291,64,'cypress'),(312,63,'cypress'),(332,63,'cypress'),(290,75,'olive'),
        (301,77,'cypress'),(309,79,'cypress'),(330,84,'cypress'),(291,90,'cypress'),
        (307,90,'cypress'),(344,74,'cypress')):
        cap(w,x,5,z,kind)
    for x,z in ((63,45),(76,45),(91,45),(102,45),(121,45),(143,45),
                (63,56),(84,56),(105,56),(125,56),(144,56),(64,92),(104,92),(143,92),
                (268,45),(289,45),(309,45),(326,45),(348,45),
                (269,56),(291,56),(312,56),(332,56),(348,56),(268,92),(290,92),(310,92),(348,92)):
        w.set(x,6,z,SHADOW)
        w.box(x,7,z,x,9,z,'dark_oak_fence')
        w.set(x,10,z,'lantern')
    for x,z in ((64,20),(64,32),(74,45),(98,45),(107,76),(121,76),(291,79),(307,79),
                (294,91),(300,91),(324,29),(315,29)):
        model(w,x,6,z,'potted_tall_oak')
    for x,z,length in ((64,102,4),(86,102,5),(132,102,5),(270,102,5),(299,102,5),(338,102,5)):
        for i in range(length):
            pos='left' if i==0 else 'right' if i==length-1 else 'middle'
            model(w,x+i,6,z,'bench_raw_dark_oak_wood',N,pos=pos)
        model(w,x+length,6,z,'potted_tall_sakura',N)


def build(w):
    paving(w)
    for seed,record in enumerate(HOUSES,1):
        house(w,record,seed)
    church(w)
    street(w)
