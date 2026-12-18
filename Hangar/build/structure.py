"""Hangar envelope, running gear and the exposed steelwork."""
from math import ceil, floor, sin, cos, tau
from random import Random
Y='yuushya:'
R='rechiseled:'
STEEL='gray_concrete'
EDGE='polished_deepslate'
STIFF='polished_basalt'
DARK=R+'netherite_block_smooth'
IRON=R+'iron_block_processed'
LIGHT=R+'iron_block_smooth'
SILVER=Y+'reinforced_concrete'
SHEET=Y+'a_light_gray_vertical_compact'
GRAY=Y+'a_gray_vertical_compact'
RIB=Y+'a_metal_blindwall_0'
ROD=Y+'steel_structure'
GLASS='gray_stained_glass'
BEAM=Y+'steel_structure_horizontal'
VBEAM=Y+'steel_structure_vertical'
C=82
ZLINES=range(32,153,12)
def height(x):
    return 42-max(0,ceil((abs(x-C)-24)/4))
def beam(w,a,b):
    # load-bearing members, with the grain of the metal along their length
    i=max(range(3),key=lambda i:abs(b[i]-a[i]))
    w.box(*a,*b,STIFF,axis='xyz'[i])
def pillar(w,x,z,h):
    w.box(x,5,z,x,h,z,STIFF,axis='y')
    for y in (5,6,11,18,25,h-1):
        w.set(x,y,z,EDGE)
def wall(w):
    for sign in (-1,1):
        x=C+50*sign
        out='west' if sign<0 else 'east'
        w.box(x,5,32,x,34,152,SHEET,pos='middle')
        w.box(x,5,32,x,6,152,SILVER,facing=out)
        for y in (11,17,24,33):
            beam(w,(x,y,32),(x,y,152))
        for z in ZLINES:
            pillar(w,x,z,35)
            pillar(w,x-sign,z,34)
            w.box(x+sign,6,z,x+sign,34,z,STEEL)
            w.box(x+sign,5,z-1,x+sign,6,z+1,SILVER,facing=out)
            w.box(x-sign*2,23,z,x-sign*2,33,z,EDGE)
        for n,z in enumerate(range(32,152,12)):
            if n in (0,2,4,5,7,9):
                w.box(x,20,z+1,x,23,z+11,GLASS)
                beam(w,(x,19,z+1),(x,19,z+11))
                w.box(x+sign,21,z+1,x+sign,21,z+11,'iron_bars',north=True,south=True)
                for a in (3,6,9):w.box(x+sign,20,z+a,x+sign,23,z+a,'iron_bars')
            if n in (1,3,6,8):
                for a,b in [(16,31),(31,16)]:
                    w.line((x-sign,a,z+1),(x-sign,b,z+11),STEEL)
            for y in (9,14,25,30):
                if y!=25:w.box(x-sign,y,z+1,x-sign,y,z+11,Y+'horizontal_post_gray_concrete',facing='east')
            for k in range(2,12,2):
                w.box(x+sign,7,z+k,x+sign,16,z+k,Y+'grille_1',facing=out)
                w.box(x+sign,25,z+k,x+sign,33,z+k,Y+'grille_1',facing=out)
            # Vertical downpipe, splash shoe and a lit utility recess.
            if n%2==0:
                w.box(x+sign,5,z+1,x+sign,34,z+1,Y+'pipe_vertical',facing=out)
                w.set(x+sign,5,z+1,EDGE)
                w.box(x+sign,6,z+4,x+sign,8,z+8,R+'iron_block_reinforced')
                w.box(x+sign*2,6,z+5,x+sign*2,7,z+7,Y+'ventilator',facing=out)
                w.box(x+sign,9,z+4,x+sign,9,z+8,'polished_deepslate_slab')
                w.set(x+sign,11,z+6,'sea_lantern')
                w.box(x+sign,12,z+5,x+sign,12,z+7,'polished_deepslate_slab')
                for t in (3,9):
                    w.set(x+sign*3,5,z+t,'black_concrete')
                    w.set(x+sign*3,6,z+t,'yellow_concrete')
        beam(w,(x+sign,34,32),(x+sign,34,152))
        beam(w,(x-sign,24,33),(x-sign,24,151))
        for z in range(38,152,12):
            w.set(x-sign*2,24,z,STEEL)
            w.set(x-sign*2,23,z,'sea_lantern')
            w.set(x-sign*2,22,z,Y+'fluorescent_lamp',facing=out,form=0)

def gable(w,z,sign):
    out='south' if sign==1 else 'north'
    a=z+sign
    for x in range(32,133):
        d=abs(x-C)
        h=height(x)
        w.box(x,5,z,x,h-1,z,SHEET,pos='middle')
        w.box(x,5,z,x,6,z,SILVER,facing=out)
        if d<49:
            w.box(x,27,z,x,32,z,GLASS)
        # Recessed triangular side lights and the rectangular central transom.
        limit=min(40,33+(27-d)//2)
        if limit>=34:
            w.box(x,34,z,x,limit,z,GLASS)
        if 8<=d<=26:
            w.set(x,limit+1,z,SILVER,facing=out)
        if d in (9,27,39,49):
            w.box(x,26,z,x,(41 if d==9 else 33),z,STEEL)
            w.box(x,26,a,x,(41 if d==9 else 33),a,SILVER,facing=out)
        if (x-C)%3==0 and d not in (9,27,39):
            w.box(x,27,a,x,32,a,'iron_bars')
            if limit>=34:w.box(x,34,a,x,limit,a,'iron_bars')
        if d>27 and d%2==0 and h>34:w.box(x,34,a,x,h-1,a,Y+'grille_1',facing=out)
        w.set(x,h,a,EDGE)
    for y in (26,33):
        beam(w,(32,y,z),(132,y,z))
        w.box(33,y,a,131,y,a,SILVER,facing=out)
    for y,width in [(29,48),(36,21),(38,17)]:
        for x in range(C-width,C+width+1):
            if abs(x-C) in (9,27,39):continue
            w.set(x,y,a,'iron_bars',east=True,west=True)
    for s in (-1,1):
        for k in (38,49):
            pillar(w,C+s*k,z,25)
            w.box(C+s*k,5,a,C+s*k,25,a,STEEL)
        for y in (11,18,25):beam(w,(C+s*39,y,z),(C+s*48,y,z))
        for k in (40,42,44,46,48):
            w.box(C+k*s,7,a,C+k*s,24,a,Y+'grille_1',facing=out)
        # Chevrons visible from inside in the outer glass bays.
        for k in (29,41):
            w.line((C+k*s,27,z-sign),(C+(k+5)*s,32,z-sign),STEEL)
        for k in (9,27,39,49):
            w.box(C+s*k,26,z-sign,C+s*k,(40 if k==9 else 33),z-sign,STEEL)
    # Suspended track beam spanning the doorway.
    beam(w,(44,26,z-sign),(120,26,z-sign))
    w.box(44,26,z-sign*2,120,26,z-sign*2,BEAM,facing='south')
    w.box(44,26,z+sign*2,120,26,z+sign*2,'polished_andesite_slab',type='top')
    if sign==1:
        w.air(62,5,z,102,25,z)
        for s in (-1,1):
            # Double sliding leaves, one riding a block behind the other.
            for t in range(21,38):
                x=C+s*t
                v=z-int(t>31)
                w.air(x,5,z-1,x,25,z)
                w.box(x,5,v,x,25,v,RIB,facing=out)
                if t in (21,31,37):
                    w.box(x,5,v,x,25,v,STEEL)
                    w.box(x,5,v-1,x,25,v-1,STIFF,axis='y')
                    w.set(x,25,v+1,EDGE)
                    w.set(x,24,v+1,IRON)
                elif t%3==0:
                    w.box(x,5,v-1,x,25,v-1,Y+'post_gray_concrete',facing='south')
                w.set(x,5,v,R+'iron_block_reinforced')
                w.set(x,25,v,EDGE)
            for k in (6,16):
                for b,e in [(k,k+8),(k+8,k)]:
                    w.line((C+s*22,b,z-1),(C+s*30,e,z-1),STEEL)
            for j in (22,35):
                x=C+s*j
                w.box(x-1,5,z-3,x+1,7,z-2,R+'iron_block_reinforced')
                w.set(x,7,z-3,'observer',facing='north')
                w.set(x,6,z-3,'yellow_concrete')
                w.set(x,8,z-3,'red_stained_glass')
                w.set(x,9,z-3,'redstone_torch')
                w.box(x,8,z-2,x,24,z-2,VBEAM,facing='south')
                w.set(x,25,z-2,EDGE)
            for y in range(5,11):
                w.set(C+s*21,y,z+1,'black_concrete' if y%2 else 'yellow_concrete')
    else:
        rear(w)

def rear(w):
    # Closed segmented cargo door with a row of vision panels at eye level.
    for x in range(44,121):
        d=abs(x-C)
        if d<19:
            w.box(x,5,32,x,20,32,RIB,facing='north')
            if d%6!=0:w.box(x,9,32,x,10,32,GLASS)
            else:w.box(x,5,32,x,20,32,STEEL)
            w.set(x,5,32,EDGE)
        elif d in (19,29,38):
            pillar(w,x,32,25)
            w.box(x,5,33,x,25,33,STEEL)
    for y in (11,18,21):
        beam(w,(44,y,32),(62,y,32))
        beam(w,(102,y,32),(120,y,32))
    for s in (-1,1):
        x=C+25*s
        w.box(x-2,5,32,x+2,9,32,STEEL)
        w.box(x-2,9,30,x+2,9,31,'polished_deepslate_slab',type='top')
        w.box(x-1,8,32,x+1,8,32,'sea_lantern')
        w.box(x-1,8,33,x+1,8,33,'green_stained_glass')
        for k in (0,1):
            for j in (0,1):
                w.set(x+k,5+j,32,'birch_door',facing='south',half='lower' if j==0 else 'upper',hinge='left' if k==0 else 'right')
        w.sign(x,7,33,'south',['','← EXIT →','STAFF',''])
        for j in (-3,3):
            w.set(x+j,5,34,'black_concrete')
            w.set(x+j,6,34,'yellow_concrete')
        # Loading dock at the back, separate from the central display zone.
        xx=C+34*s
        for z in (30,33):
            w.box(xx-2,6,z,xx+2,9,z,R+'iron_block_reinforced')
            for u in range(-2,3,2):
                w.set(xx+u,8,z, 'blast_furnace',facing='south' if z==33 else 'north')
            w.box(xx-2,5,z,xx+2,5,z,EDGE)
        for t in (21,18):
            w.box(C+s*t,5,32,C+s*t,11,32,STEEL)
            w.box(C+s*t,5,33,C+s*t,8,33,'yellow_concrete')
            w.set(C+s*t,6,33,'black_concrete')
            w.set(C+s*t,8,33,'black_concrete')
    for z in (31,33):
        w.box(62,21,z,102,21,z,EDGE)
        w.box(62,22,z,102,22,z,BEAM,facing='south')
        for x in range(66,100,8):
            w.box(x-1,20,z,x+1,20,z,'sea_lantern')
    for x in (52,72,92,112):
        w.box(x-3,4,23,x+3,4,29,'polished_andesite')
        for t in (-3,3):w.box(x+t,4,23,x+t,4,29,'yellow_concrete')
        if x in (52,112):
            for u in (-1,1):
                w.box(x+u,5,25,x+u,6,28,'barrel',facing='up')
            w.box(x-1,7,25,x+1,7,28,'gray_carpet')
            w.box(x,5,25,x,6,28,'green_terracotta')
