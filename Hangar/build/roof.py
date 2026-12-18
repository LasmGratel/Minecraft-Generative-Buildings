"""Steel trusses, raised skylights, light systems, service runs and winter decor."""
from structure import *

def skin(w):
    rng=Random(2901)
    for x in range(31,134):
        h=height(x)
        d=abs(x-82)
        w.box(x,h,31,x,h,153,Y+'a_light_gray_vertical_compact',pos='middle')
        if d%4==0 or d==51:
            w.box(x,h,31,x,h,153,'polished_andesite')
        if d%4==1 and d>24:
            w.box(x,h,31,x,h,153,'polished_andesite')
            w.box(x,h+1,32,x,h+1,152,'polished_andesite_slab')
        for z in (31,153):w.set(x,h,z,EDGE)
        # Snow accumulates in drifts, leaving the seams and skylights exposed.
        for z in range(33,152):
            a=.52*sin(z*.14+x*.05)+.4*cos(x*.27-z*.12)+.27*sin(x*.87+z*.36)+rng.uniform(-.15,.15)
            if a>.24 and w.grid[h+1,z,x]==0 and d%4!=0:
                w.set(x,h+1,z,'snow',layers=min(4,1+int((a-.24)*4)))
    # Five bands of industrial north lights, each separately framed and glazed.
    for dx in (-38,-18,0,18,38):
        x=C+dx
        h=height(x)
        for z in range(38,152,12):
            for u in range(x-2,x+3):
                for v in range(z-4,z+5):
                    y=height(u)
                    w.air(u,y+1,v,u,y+2,v)
                    if abs(u-x)==2 or abs(v-z)==4:
                        w.set(u,y,v,EDGE)
                        w.set(u,h+1,v,'polished_deepslate_slab')
                    else:
                        w.set(u,y,v,'light_blue_stained_glass')
                        if v==z:w.set(u,y,v,'gray_stained_glass')
                        if v==z:w.set(u,y+1,v,'iron_bars',east=True,west=True)
    # Vented rooftop cowls, flashing and rain caps.
    for x in (59,105):
        for z in (44,80,104,140):
            h=height(x)
            w.box(x-1,h+1,z-2,x+1,h+1,z+2,EDGE)
            w.box(x-1,h+2,z-2,x+1,h+2,z+2,Y+'a_metal_blindwall_1',facing='south')
            w.box(x-1,h+3,z-2,x+1,h+3,z+2,'smooth_stone_slab')
    for x in (31,133):
        for z in (32,152):
            w.set(x,36,z,'red_stained_glass')
            w.set(x,37,z,'redstone_torch')

def truss(w,z):
    # Tapered bottom chord, pitched top chord, triangulated webs.
    for x in range(34,131):
        h=height(x)
        w.set(x,h-1,z,STIFF,axis='x')
        w.set(x,h-6,z,STEEL)
        w.set(x,h-7,z,BEAM,facing='south')
        if height(x+1)!=h:
            w.set(x,min(h,height(x+1))-1,z,EDGE)
            w.set(x,min(h,height(x+1))-6,z,EDGE)
    for n,x in enumerate(range(34,130,6)):
        t=x+6
        a=(x,height(x)-(6 if n%2 else 1),z)
        b=(t,height(t)-(1 if n%2 else 6),z)
        last=a[1]
        for i in range(7):
            y=round(a[1]+(b[1]-a[1])*i/6)
            w.box(x+i,min(last,y),z,x+i,max(last,y),z,EDGE)
            last=y
        if n%2==0:w.box(x,height(x)-5,z,x,height(x)-2,z,VBEAM,facing='south')
        for u in (x,t):
            for y in (height(u)-1,height(u)-6):
                w.set(u,y,z,EDGE)
                if u in (46,58,70,82,94,106,118):
                    w.set(u,y,z-1,'stone_button',face='wall',facing='north')
                    w.set(u,y,z+1,'stone_button',face='wall',facing='south')
    for s in (-1,1):
        a,b=C+s*48,C+s*40
        w.line((a,23,z),(b,30,z),STIFF,axis='y')
        w.line((a,24,z),(b,31,z),STEEL)
        w.box(a,24,z-1,a,31,z+1,STEEL)
        w.box(a,25,z,a,33,z,VBEAM,facing='south')

def services(w):
    # Purlins, suspended rails and sprinklers run the whole length of the workshop.
    for dx in (-47,-43,-33,-26,-22,-12,-6,6,12,22,26,33,43,47):
        x=C+dx
        h=height(x)
        w.box(x,h-1,33,x,h-1,151,STIFF,axis='z')
    for s in (-1,1):
        x=C+s*32
        w.box(x,28,33,x,28,151,EDGE)
        w.box(x,27,33,x,27,151,BEAM,facing='west')
        for z in range(44,152,12):
            w.box(x,29,z,x,33,z,VBEAM,facing='east')
            w.set(x,28,z,STIFF,axis='z')
        x=C+s*44
        w.box(x,23,33,x,23,151,Y+'horizontal_post_gray_concrete',facing='west')
        w.box(x,26,33,x,26,151,Y+'horizontal_pole_red_concrete',facing='west')
        for z in range(38,152,12):
            w.box(x,27,z,x,height(x)-1,z,'chain')
            w.box(x,24,z,x,25,z,'chain')
            w.set(x,26,z,'red_concrete')
        for z in (50,86,110,134):
            # The cross runs turn up into the roof at each end.
            w.box(C-39,32,z,C+39,32,z,Y+'horizontal_pole_red_concrete',facing='north')
            x=C+s*44
            w.box(x,27,z,x,32,z,Y+'pole_red_concrete',facing='east')
            w.box(x,32,z,C+s*39,32,z,Y+'horizontal_pole_red_concrete',facing='north')
            w.set(x,32,z,'red_concrete')
            for d in range(4,40,9):
                u=C+s*d
                w.box(u,33,z,u,height(u)-2,z,'chain')
                w.set(u,31,z,'lightning_rod',facing='down')
    # Paired cool-white pendants below each alternate cross frame.
    for z in range(44,152,12):
        for x in (43,61,76,88,103,121):
            y=height(x)-10
            w.box(x,y+1,z,x,y+3,z,'chain')
            w.box(x-1,y,z,x+1,y,z,'polished_deepslate_slab',type='top')
            w.set(x,y-1,z,'sea_lantern')
            for k in (x-1,x+1):
                w.set(k,y-1,z,Y+'fluorescent_lamp',facing='north',form=int(k>x))
    # Indirect fill on the polished floor below the pendants.
    for x in range(54,112,8):
        for z in range(40,151,8):
            for y,level in ((9,15),(18,12)):
                if w.grid[y,z,x]==0:w.set(x,y,z,'light',level=level)

def ornament(w,x,y,z,kind,plane):
    # Ice stars cut from luminous blocks with suspended crystal tails.
    def put(i,j,b):
        w.set(x+(i if plane else 0),y+j,z+(0 if plane else i),b)
    co='sea_lantern'
    ice='light_blue_stained_glass'
    if kind=='star':
        pattern=['...*...','..o*o..','**o*o**','.o***o.','..*o*..','.*o.o*.','*o...o*']
    elif kind=='flake':
        pattern=['.o.*.o.','.*o*o*.','..o*o..','**o*o**','..o*o..','.*o*o*.','.o.*.o.']
    else:
        pattern=['..***..','.**o**.','*o*o*o*','**o*o**','*o*o*o*','.**o**.','..***..']
    for row,p in enumerate(pattern):
        for i,s in enumerate(p):
            if s!='.':put(i-3,3-row,co if s=='*' else ice)
    w.box(x,y+4,z,x,height(x)-7,z,'chain')
    if kind=='star':
        w.box(x,y-3,z,x,y-2,z,'chain')
    if kind=='orb':
        for u in range(-3,4):
            for v in range(-3,4):
                for j in range(-3,4):
                    if u*u+v*v+j*j<=11:
                        w.set(x+u,y+j,z+v,co if (u+v+j)%3==0 else ice)
    for i in (-4,-5,-6):
        put(0,i,co if i==-5 else ice)
    w.set(x,y-7,z,'end_rod',facing='down')

def build(w):
    skin(w)
    for z in range(44,152,12):truss(w,z)
    services(w)
    for x,y,z,kind,plane in [(82,28,56,'orb',True),(66,27,80,'flake',False),(98,28,80,'star',True),
                              (82,28,104,'orb',False),(67,27,116,'star',True),(98,27,128,'flake',True)]:
        ornament(w,x,max(28,y),z,kind,plane)
