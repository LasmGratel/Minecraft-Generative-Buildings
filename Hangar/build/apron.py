"""Winter apron furniture: floodlight gantries, festoons, blank board and blast fence."""
from math import sin, cos
from random import Random

STEEL = 'yuushya:steel_structure'
BEAM = 'yuushya:steel_structure_horizontal'
ANG = 'polished_andesite'
DARK = 'polished_deepslate'
SLAB = 'polished_deepslate_slab'
LEFT, RIGHT, LINE = 21, 143, 182


def _rails(w,x,z,X,Z,y,opening=None):
    for a in range(x,X+1):
        for b in range(z,Z+1):
            if (a,b)==opening or (x<a<X and z<b<Z):
                continue
            w.set(a,y,b,'iron_bars',north=b>z and a in (x,X),
                  south=b<Z and a in (x,X),west=a>x and b in (z,Z),
                  east=a<X and b in (z,Z))


def _tower(w,x,z):
    # Six stacked braced bays, individual bolted pads and a ladder inside.
    w.box(x-4,5,z-4,x+4,5,z+4,'smooth_stone_slab',type='bottom')
    w.box(x-3,5,z-3,x+3,5,z+3,ANG)
    for dx in (-3,3):
        for dz in (-3,3):
            a,b=x+dx,z+dz
            w.box(a-1,5,b-1,a+1,5,b+1,'stone_bricks')
            w.set(a,6,b,'chiseled_stone_bricks')
            w.box(a,7,b,a,42,b,STEEL,facing='south',form=0)
            for i,j in ((1,0),(-1,0),(0,1),(0,-1)):
                w.set(a+i,6,b+j,'light_weighted_pressure_plate')
    for level in range(7,43,6):
        for side in (-3,3):
            w.box(x-2,level,z+side,x+2,level,z+side,BEAM,facing='south')
            w.box(x+side,level,z-2,x+side,level,z+2,BEAM,facing='east')
            for d in (-1,1):
                # Thin paired stair halves meet at their high ends. The two
                # diagonals share one gusset at the crossing of each bay.
                for k in (1,2,4,5):
                    i=d*(k-3)
                    w.set(x+i,level+k,z+side,'polished_andesite_stairs',
                          facing='east' if d>0 else 'west')
                    w.set(x+side,level+k,z+i,'polished_andesite_stairs',
                          facing='south' if d>0 else 'north')
                    w.set(x+i,level+k-1,z+side,'polished_andesite_slab',type='top')
                    w.set(x+side,level+k-1,z+i,'polished_andesite_slab',type='top')
            w.set(x,level+3,z+side,DARK)
            w.set(x+side,level+3,z,DARK)
            for i in (-1,1):
                w.set(x+i,level+2,z+side,'polished_andesite_stairs',half='top',
                      facing='east' if i<0 else 'west')
                w.set(x+side,level+2,z+i,'polished_andesite_stairs',half='top',
                      facing='south' if i<0 else 'north')
    # Maintenance landing, kick rail and open ladder hatch.
    w.box(x-5,43,z-4,x+5,43,z+4,SLAB,type='top')
    for i in (-3,3):
        w.box(x+i,43,z-4,x+i,43,z+4,DARK)
        w.box(x-5,43,z+i,x+5,43,z+i,DARK)
    _rails(w,x-5,z-4,x+5,z+4,44)
    w.box(x-2,6,z-2,x-2,43,z-2,'polished_basalt',axis='y')
    w.box(x-2,6,z-1,x-2,43,z-1,'ladder',facing='south')
    w.set(x-2,44,z-1,'iron_trapdoor',facing='south',open=True)
    for dx in (-5,5):
        for dz in (-4,4):
            w.set(x+dx,44,z+dz,DARK)
    # Backplate, swivel yokes, asymmetric snoods, and two returns over the apron.
    for dz in (-3,3):
        w.box(x-4,45,z+dz,x+4,45,z+dz,BEAM,facing='south')
        for dx in (-4,-2,0,2,4):
            a,b=x+dx,z+dz
            w.set(a,44,b,'andesite_wall',up=True)
            w.set(a,46,b,'grindstone',face='floor',facing='south')
            w.set(a,47,b,'black_concrete')
            w.set(a,47,b+(1 if dz>0 else -1),'ochre_froglight',axis='z')
            w.set(a,48,b,SLAB,type='bottom')
            w.set(a,48,b+(1 if dz>0 else -1),'iron_trapdoor',facing='south')
    sign=1 if x==LEFT else -1
    w.set(x+5*sign,44,z,DARK)
    w.set(x+5*sign,45,z,DARK)
    # The switchgear sits off the ladder line.
    w.box(x+1,6,z,x+2,7,z,'light_gray_concrete')
    w.set(x+1,7,z+1,'lever',face='wall',facing='south',powered=True)
    w.set(x+2,7,z+1,'stone_button',face='wall',facing='south')
    w.box(x+1,8,z,x+2,8,z,'iron_trapdoor',facing='south')


def _festoon(w):
    start,end=LEFT+5,RIGHT-5
    def height(x):
        t=(x-start)/(end-start)
        return round(45-32*t*(1-t))
    for x in range(start+1,end):
        y=height(x)
        west,east=height(x-1),height(x+1)
        # The short posts bridge height changes in the catenary. A bottom slab
        # gives the hanging lantern a sturdy underside, even after updates.
        if max(west,east)>y:
            w.set(x,y+1,LINE,'polished_blackstone_wall',up=True,
                  west='low' if west>y else 'none',east='low' if east>y else 'none')
            w.set(x,y,LINE,'polished_blackstone_wall',up=True,
                  west='low' if west==y else 'none',east='low' if east==y else 'none')
        else:
            w.set(x,y,LINE,'chain',axis='x')
        if (x-82)%4==0:
            if max(west,east)>y:
                w.set(x,y,LINE,'polished_blackstone')
            else:
                w.set(x,y,LINE,'polished_blackstone_slab',type='bottom')
            w.set(x,y-1,LINE,'lantern',hanging=True)


def _screen(w):
    # Inactive 25 x 14 screen facing south. The catwalk, ribs and cable
    # conduits are on the hangar side, away from the exposed black face.
    for a in (126,146):
        w.box(a-2,5,158,a+2,5,162,ANG)
        w.box(a-1,6,159,a+1,6,161,'stone_bricks')
        w.box(a-1,7,160,a+1,13,160,'light_gray_concrete')
        w.box(a,7,159,a,13,161,'light_gray_concrete')
        w.box(a-1,14,159,a+1,14,161,DARK)
        for i in (-1,1):
            w.set(a+i,7,159,'polished_andesite_stairs',facing='south')
            w.set(a+i,7,161,'polished_andesite_stairs',facing='north')
    w.box(122,15,159,150,15,162,SLAB,type='top')
    w.box(122,15,161,150,15,161,BEAM,facing='south')
    w.box(123,16,161,149,31,162,'gray_concrete')
    w.box(124,17,162,148,30,162,'black_concrete')
    w.box(123,16,163,149,16,163,SLAB,type='top')
    w.box(123,31,163,149,31,163,SLAB,type='bottom')
    for a in (123,149):
        w.box(a,17,163,a,30,163,'polished_basalt',axis='y')
    for a in (124,130,136,142,148):
        w.box(a,16,160,a,30,160,STEEL,facing='north',form=0)
    for y in (17,24,30):
        w.box(123,y,160,149,y,160,BEAM,facing='south')
    for a in (127,133,139,145):
        w.box(a,17,160,a,29,160,'yuushya:pipe_vertical',facing='north')
        w.box(a-1,18,160,a+1,19,160,'light_gray_concrete')
        w.set(a,19,159,'iron_trapdoor',facing='south',open=True)
    w.box(122,15,156,150,15,158,SLAB,type='top')
    _rails(w,122,156,150,159,16)
    w.box(146,7,159,146,15,159,DARK)
    w.box(146,6,158,146,15,158,'ladder',facing='north')
    w.box(146,6,159,146,6,159,DARK)
    w.box(122,32,160,150,32,163,SLAB,type='bottom')
    w.box(122,32,156,150,32,159,SLAB,type='top')
    _rails(w,122,156,150,159,33)
    w.box(124,16,160,124,32,160,DARK)
    w.box(124,16,159,124,32,159,'ladder',facing='north')
    w.set(124,33,159,'iron_trapdoor',facing='north',open=True)


def _blast_fence(w):
    # Eight modules slope toward the display, with narrow horizontal ribs
    # beneath the upper edge. Leave two clear blocks to the left guide lights.
    for x in range(112,144):
        white=((x-112)//4)%2==1
        color='white_concrete' if white else 'red_concrete'
        stair='yuushya:stairs_'+color
        w.box(x,5,169,x,6,173,color)
        w.box(x,7,169,x,8,172,color)
        w.box(x,9,169,x,11,171,color)
        w.set(x,7,173,stair,facing='north',half='bottom',shape='straight')
        w.set(x,9,172,stair,facing='north',half='bottom',shape='straight')
        w.set(x,12,170,stair,facing='south',half='bottom',shape='straight')
        w.set(x,12,171,color)
        w.set(x,12,172,'iron_trapdoor',facing='north',half='bottom')
        w.set(x,10,172,'iron_trapdoor',facing='north',half='top')
    for x in range(112,144,4):
        w.box(x,5,168,x,10,168,STEEL,facing='north',form=0)
        w.box(x,5,166,x,5,167,DARK)
        w.set(x,6,167,'polished_deepslate_stairs',facing='south')
    for x in (112,143):
        w.set(x,13,171,'lightning_rod',facing='up')


def _drifts(w):
    rng=Random(7454)
    banks=[(43,157,12,6,4.1),(52,158,8,4,2.5),(35,159,8,5,1.8),
           (12,159,9,8,1.6),(4,175,6,11,2.0),(4,196,5,14,1.4),
           (157,161,11,6,2.2),(167,169,8,12,2.7),(172,191,5,17,1.4),
           (148,203,8,4,.8),(18,204,9,5,.6)]
    for x in (*range(61),*range(151,177)):
        for z in range(155,209):
            h=sum(v*max(0,1-((x-a)/sx)**2-((z-b)/sz)**2)**1.34
                  for a,b,sx,sz,v in banks)
            h*=min(1,((x-54)**2+(z-157)**2)**.5/3)
            if h<.05 or w.get(x,4,z)=='minecraft:ochre_froglight':
                continue
            h*=1+.092*sin(x*.76+z*.41)+.078*cos(x*.87-z*.5)
            f,layers=divmod(max(1,round(h*8+rng.uniform(-.65,.65))),8)
            if f:
                w.box(x,5,z,x,4+f,z,'snow_block')
            if layers:
                w.set(x,5+f,z,'snow',layers=layers)


def build(w):
    _drifts(w)
    _screen(w)
    _blast_fence(w)
    for x in (LEFT,RIGHT):
        _tower(w,x,LINE)
    _festoon(w)
