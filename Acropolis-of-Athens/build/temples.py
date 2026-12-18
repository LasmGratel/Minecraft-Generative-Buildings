"""The Parthenon and Erechtheion, placed in the rotated site plan.

Coordinates use the block beneath a visitor's feet. The plan is rasterized
backwards (one test per world cell), so oblique stair courses and cut stones
do not develop pinholes. The column shafts are independent vertical solids.
"""
from math import cos, sin, radians, floor
from random import Random

C, S = cos(radians(18)), sin(radians(18))
P1 = (199, 222)
P3 = (175, 168)
Y = 'yuushya:'
R = 'rechiseled:'
ASHLAR = Y+'pale_bricks_0'
LONG = Y+'pale_bricks_1'
JOINT = Y+'pale_bricks_2'
OLD = Y+'pale_bricks_3'
PAVING = Y+'smooth_sandtile'
BUFF = R+'bone_block_smooth'
RIB = R+'bone_block_pillar'
REED = R+'bone_block_bundled'
ROSETTE = R+'bone_block_decorated_bordered'
MENDED = 'smooth_quartz'
NEW = 'quartz_pillar'
BAND = R+'quartz_block_bordered'
FLUTE = R+'quartz_block_chiseled_pillar'
STONE = (LONG,LONG,LONG,ASHLAR,ASHLAR,JOINT,OLD,BUFF)
COURSE = (ASHLAR,ASHLAR,LONG,LONG,JOINT,OLD,PAVING)
DARK = 'polished_tuff'
AIR = 'minecraft:air'


def xy(center, u, v):
    return round(center[0]+u*C+v*S), round(center[1]-u*S+v*C)


def cells(center, u0, v0, u1, v1):
    corners=[xy(center,u,v) for u in (u0,u1) for v in (v0,v1)]
    for x in range(min(q[0] for q in corners)-1,max(q[0] for q in corners)+2):
        for z in range(min(q[1] for q in corners)-1,max(q[1] for q in corners)+2):
            if center==P3 and not (159<=x<=192 and 155<=z<=180):
                continue
            u=(x-center[0])*C-(z-center[1])*S
            v=(x-center[0])*S+(z-center[1])*C
            if u0<=u<=u1 and v0<=v<=v1:
                yield x,z,u,v


def sheet(w, center, u0,v0,u1,v1,y,b,**attrs):
    for x,z,_,_ in cells(center,u0,v0,u1,v1):
        w.set(x,y,z,b,**attrs)


def slab(w,x,y,z,kind='smooth_quartz_slab',half='bottom'):
    w.set(x,y,z,kind,type=half,waterlogged=False)


def plaque(w,x,y,z,face,lines):
    dx,dz={'north':(0,-1),'east':(1,0),'south':(0,1),'west':(-1,0)}[face]
    w.set(x,y+1,z,'polished_tuff')
    w.set(x,y+2,z,'chiseled_tuff_bricks')
    w.sign(x+dx,y+2,z+dz,face,lines,'dark_oak','white',False)


def fragments(w,center,items,rng):
    # Recovered architectural fragments on the stone floor, never in the nave.
    for u,v,kind,y in items:
        x,z=xy(center,u,v)
        if w.get(x,y,z)!=AIR: continue
        if kind=='drum':
            w.set(x,y,z,rng.choice([NEW,'bone_block',RIB]),axis='x')
            if w.get(x+1,y,z)==AIR and w.get(x+1,y-1,z)!=AIR:
                w.set(x+1,y,z,REED)
        elif kind=='capital':
            w.set(x,y,z,ROSETTE)
            slab(w,x,y+1,z,'cut_sandstone_slab')
        elif kind=='broken':
            w.set(x,y,z,'smooth_sandstone_stairs',facing=rng.choice(['west','east','north','south']))
        else:
            slab(w,x,y,z,rng.choice(['smooth_sandstone_slab','smooth_quartz_slab','cut_sandstone_slab']))


def doric(w,u,v,n,h=10,repaired=False):
    """Two-metre drums; one run of closely fitted blocks per course."""
    fx,fz=P1[0]+u*C+v*S,P1[1]-u*S+v*C
    x,z=floor(fx),floor(fz)
    rng=Random(1700+n)
    old=rng.choice([REED,REED,REED,RIB,'bone_block'])
    # Drum junctions are warm rather than a dark ornamental stripe.
    seam=3+n%4
    for level in range(1,min(9,h)+1):
        y=46+level
        mat=REED if level==1 else old
        if level==seam or level==9:
            mat=RIB
        if level in (2,7) and n%5==1:
            mat='bone_block'
        if repaired and ((n+level)%7 in (0,1,2) or (n%3==0 and level>=6)):
            mat=NEW
        elif not repaired and n%7==0 and level in (4,5):
            mat=NEW
        for a,b in ((0,0),(0,1),(1,0),(1,1)):
            block=mat
            if repaired and (level+3*a+5*b+n)%19==0: block=MENDED
            if h<10 and level==h and (a+b*2+n)%4==0:
                slab(w,x+a,y,z+b,'smooth_sandstone_slab')
            else:
                w.set(x+a,y,z+b,block)
    if h<10:
        return
    # Echinus surrounding the shaft and an overhanging stepped abacus.
    cap=BAND if repaired else ROSETTE
    w.box(x,56,z,x+1,56,z+1,cap)
    for a,b in ((-1,0),(-1,1),(2,0),(2,1),(0,-1),(1,-1),(0,2),(1,2)):
        if w.get(x+a,56,z+b)==AIR:
            slab(w,x+a,56,z+b,'smooth_quartz_slab' if repaired or n%4==0 else 'smooth_sandstone_slab','top')


def parthenon_base(w,rng):
    for x,z,u,v in cells(P1,-37.15,-17.35,37.15,17.35):
        a,b=abs(u),abs(v)
        w.set(x,43,z,rng.choice(COURSE))
        for y,outer,side in ((44,37.15,17.35),(45,36.16,16.35),(46,35.16,15.35)):
            if a>outer or b>side: break
            if y<46:
                mat=rng.choice(COURSE) if a>outer-1.6 or b>side-1.6 else ASHLAR
            elif a>30.8 or b>12.2:
                mat=rng.choice([LONG,LONG,BUFF,ASHLAR,JOINT])
            elif a<21.5 and b<9.5:
                mat=rng.choice([PAVING,PAVING,PAVING,OLD,JOINT,ASHLAR])
            else:
                mat=rng.choice(COURSE)
            w.set(x,y,z,mat)
    # Stair treads follow the two principal façades. Each horizontal row
    # is snapped to its own edge so no line of approach contains a full riser.
    for side in (-1,1):
        face='east' if side<0 else 'west'
        x0,z0=xy(P1,36.3*side,0)
        for z in range(z0-4,z0+5):
            run=[x for x in range(x0-4,x0+5)
                 if abs((x-199)*C-(z-222)*S)<=37.15]
            if not run: continue
            first=min(run) if side<0 else max(run)
            for i in range(3):
                x=first-side*i
                if i: w.box(x,44,z,x,43+i,z,ASHLAR)
                w.set(x,44+i,z,'smooth_sandstone_stairs' if i==0 else 'smooth_quartz_stairs',facing=face)
    # A south opening overlooks the ruined stretch of the long colonnade.
    _,z0=xy(P1,0,17)
    for x in range(201,207):
        first=max(z for z in range(z0-5,z0+5) if (x-199)*S+(z-222)*C<=17.35)
        for i in range(3):
            z=first-i
            if i: w.box(x,44,z,x,43+i,z,ASHLAR)
            w.set(x,44+i,z,'smooth_sandstone_stairs',facing='north')


def parthenon_order(w,rng):
    length,half_width=32.55,13.85
    pitch=length/8
    short_pitch=2*half_width/7
    # Eight columns on each front, seventeen stations down each flank.
    # The north peristyle has been re-erected. The gap faces south.
    for side in (-1,1):
        for i in range(17):
            n=i+(0 if side==-1 else 17)
            h=10 if side<0 else {6:3,7:1,8:1,9:2,10:4}.get(i,10)
            doric(w,(i-8)*pitch,side*half_width,n,h,side==-1 and 5<=i<=12)
        for j in range(1,7):
            doric(w,side*length,(j-3.5)*short_pitch,34+j+(6 if side>0 else 0),10,
                  (side<0 and j in (2,5)) or (side>0 and j==4))
    for x,z,u,v in cells(P1,-34.5,-15.58,34.5,15.58):
        a,b=abs(u),abs(v)
        end=abs(a-length)
        side=abs(b-half_width)
        # Broken architrave blocks project a little beyond the last abacus.
        long_run=(v<0 or u<-10.95 or u>11.1) and a<33.7
        is_end=end<1.17 and b<14.96
        is_side=side<1.17 and long_run
        if is_side or is_end:
            restored=(v<0 and b>12 and a<13.9) or (u<0 and a>31 and b<5)
            w.set(x,57,z, (MENDED if restored and rng.random()<.54 else rng.choice([LONG,LONG,BUFF,ASHLAR])))
            # Triglyphs and metopes on a repeated half-column rhythm.
            station=(v+half_width)/(short_pitch/2) if is_end else u/(pitch/2)
            glyph=abs(station-round(station))<.245
            block=(FLUTE if restored else REED) if glyph else rng.choice([ROSETTE,ROSETTE,JOINT,BAND])
            if not(v>12.9 and 11.1<a<12.15):
                w.set(x,58,z,block)
        if (end<=1.72 and b<=15.53) or (side<=1.65 and long_run and (v<0 or a>11.75)):
            # Cornice with a shallow projecting lip outside the frieze.
            if (end<=1.13 and b<=15.05) or (side<=1.15 and long_run):
                w.set(x,59,z,rng.choice([BUFF,BUFF,LONG,BAND]))
            else:
                slab(w,x,59,z,'smooth_quartz_slab' if (u<0 or v<0) else 'smooth_sandstone_slab')
    # West tympanum rebuilt in old stone and unmistakable white inserts.
    # At the east, only the raking courses above the corners survive.
    for face in (-1,1):
        for x,z,u,v in cells(P1,-34.5,-15.48,34.5,15.48):
            if u*face<31.05 or u*face>34.05: continue
            a=abs(v)
            height=max(0.1,4.35*(1-a/15.48))
            if face>0:
                if -7.65<v<4.2: continue
                if v<0: height=min(height,.6+(a-7.65)*1.3)
                elif v<6.45: height=min(height,.25+(v-4.2)*1.45)
            count=int(height)
            if 31.7<=u*face<=33.57:
                for i in range(count):
                    old=rng.choice([LONG,ASHLAR,JOINT,BUFF])
                    new=face<0 and (-5.85<v<3.6 or (v>7 and i==1))
                    mat=(MENDED if (int(v)+i*2)%6 else BAND) if new else old
                    w.set(x,60+i,z,mat)
            # Extending the rake by half a block deepens its shadow.
            if height>.08:
                y=60+count
                if height-count>.44:
                    w.set(x,y,z,MENDED if face<0 else BUFF)
                else:
                    slab(w,x,y,z,'smooth_quartz_slab' if face<0 else 'smooth_sandstone_slab')
    # Opposite inner porches do not carry a complete roof.
    for side in (-1,1):
        for j in range(6):
            h=10 if side<0 else (10,10,7,3,10,10)[j]
            doric(w,side*27.4,(j-2.5)*3.91,60+j+(6 if side>0 else 0),h,side>0)
        for x,z,u,v in cells(P1,-28.6,-10.65,28.6,10.65):
            if abs(u-side*27.4)>1.05 or (side>0 and abs(v)<5.35): continue
            w.set(x,57,z,rng.choice(STONE))
            if side<0 or v<0:
                slab(w,x,58,z,'smooth_quartz_slab')


def parthenon_naos(w,rng):
    for x,z,u,v in cells(P1,-24.95,-10.85,24.95,10.85):
        a,b=abs(u),abs(v)
        h=0
        # The western chamber survived in greater height than the eastern cella.
        if b>=9.3:
            if u < -14: h=10 if u<-19 else 8
            elif u < -9: h=7 if v<0 else 5
            elif v<0: h=4 if u<2 else 3 if u<14 else 6
            elif u<10: h=1 if abs(u)>4 else 0
            elif u<17: h=2
            else: h=5
            if u>21: h=8
            if h and (h>3 or abs(u)>4): h+=rng.choice((-1,0,0,0,1))
        if a>=22.95 and b>2.42:
            h=max(h,10 if u<0 else 8 if b<5.4 else 5+int((b-5)/2))
        if -10.6<u<-9.05 and b>1.8: h=max(h,6 if b>6 else 3)
        if a>=22.95 and b<=2.42 and u<0:
            w.set(x,55,z,BUFF)
            w.set(x,56,z,ROSETTE)
        if h<=0: continue
        for j in range(1,h+1):
            mat=rng.choice(STONE)
            if j==1: mat=PAVING
            if j==2: mat=OLD
            if j==10: mat=ROSETTE
            if 22.95<a and 2.4<b<3.25: mat=REED
            if v< -9.3 and -8.7<u<10 and j>=3: mat=MENDED if j%2 else BAND
            if j==h and h<10 and rng.random()<.28:
                slab(w,x,46+j,z,'smooth_sandstone_slab' if h<4 else 'smooth_quartz_slab')
            else: w.set(x,46+j,z,mat)
    # Bases of the inner colonnade and the surviving outlines of the plinth.
    for v in (-6.85,6.85):
        for u in (-6,-2,2,6,10,14,18):
            x,z=xy(P1,u,v)
            h=rng.choice([1,1,2,2,3])
            w.set(x,47,z,ASHLAR)
            if h>1: w.box(x,48,z,x,46+h,z,RIB)
            else: slab(w,x,48,z,'smooth_quartz_slab')
    for u in (-20.0,-13.6):
        for v in (-4.65,4.65):
            x,z=xy(P1,u,v)
            w.set(x,47,z,BAND)
            w.set(x,48,z,REED)
            if u< -19: w.set(x,49,z,REED)
    for x,z,u,v in cells(P1,-6.8,-4.05,-2.5,4.05):
        if abs(v)>1.35:
            w.set(x,46,z,ROSETTE if abs(v)>3.2 else LONG)
            if u<-5.25: slab(w,x,47,z,'smooth_sandstone_slab')
    fragments(w,P1,[(-18,6,'drum',47),(-12,-7,'capital',47),(-3,4,'slab',47),
        (-7,8,'broken',47),(8,4,'drum',47),(11,5,'slab',47),(20,-6,'broken',47),
        (16,-5,'capital',47),(-1,9.3,'drum',47),(5,11,'capital',47),(1,11.3,'broken',47),
        (-6,12,'slab',47),(-3,12,'drum',47),(5.5,13,'slab',47),(19,7,'slab',47)],rng)
    # A compact work platform fronts the reconstructed north wall, leaving
    # the outer colonnade and the restored western pediment unobscured.
    for t in range(3):
        x,z=xy(P1,1.3+3.0*t,-8.22)
        w.box(x,47,z,x,51,z,Y+'steel_structure_vertical',facing='north')
    for x,z,u,v in cells(P1,.5,-8.87,8.0,-7.54):
        slab(w,x,50,z,'spruce_slab','top')
    plaque(w,162,43,229,'west',['01  帕特农神庙','多立克式柱廊','短边八柱','长边十七柱'])
    # Attached explanatory tablet inside the open pronaos.
    x,z=xy(P1,-24.45,5)
    x=next(k for k in range(x,x+5) if w.get(k,48,z)!=AIR)
    w.sign(x-1,48,z,'west',['01  西山花','浅色石材标记','后期修复部位','内殿露天开放'],'dark_oak','white',False)


def ionic(w,u,v,y0,capital,repair=False):
    x,z=xy(P3,u,v)
    w.set(x,y0,z,ROSETTE)
    for y in range(y0+1,capital):
        w.set(x,y,z,NEW if repair and y in (y0+1,capital-1) else REED)
    w.set(x,capital,z,'chiseled_quartz_block' if repair else ROSETTE)


def erechtheion(w,rng):
    # Lower western sanctuary, raised eastern shrine and independent porches.
    for x,z,u,v in cells(P3,-14.5,-13.48,14.7,10.05):
        body=-10.96<=u<=14.7 and abs(v)<=6.4
        north=-13.6<=u<=-3.4 and -13.46<=v<=-4.55
        south=-10.16<=u<=-.58 and 4.65<=v<=9.94
        if not (body or north or south): continue
        w.set(x,43,z,PAVING)
        w.set(x,44,z,rng.choice(COURSE))
        if north and v<=-12.25: w.set(x,44,z,'smooth_sandstone_stairs',facing='south')
        if body and u>=.2:
            w.set(x,45,z,rng.choice(COURSE))
            if u>=1.2: w.set(x,46,z,rng.choice([LONG,BUFF,ASHLAR,JOINT]))
        if south:
            w.set(x,45,z,JOINT)
            if v>8.5 or u<-9.1 or u>-1.6: w.set(x,46,z,LONG)
    # Flight from the east and the two-step walk up from the west chamber.
    for z in range(162,167):
        xs=[x for x in range(183,192) if (x-175)*C-(z-168)*S<=14.70 and abs((x-175)*S+(z-168)*C)<=6.4]
        if not xs: continue
        for i in range(3):
            x=max(xs)-i
            w.air(x,44+i,z,x,46,z)
            w.set(x,44+i,z,'smooth_quartz_stairs',facing='west')
    for z in range(166,171):
        x0=min(x for x in range(170,181) if (x-175)*C-(z-168)*S>=.2)
        for i in range(2):
            x=x0+i
            w.set(x,45+i,z,'smooth_sandstone_stairs',facing='east')
    # Doorways and fenestration are left empty in the upper half of the west wall.
    for x,z,u,v in cells(P3,-10.65,-5.75,8.45,5.75):
        n=v<=-4.58
        s=v>=4.58
        west=u<=-9.48
        east=u>=7.31
        if not (n or s or west or east): continue
        start=45 if u<.2 else 47
        head=53
        if s and u>1.5: head-=int((u+2)//4)+rng.choice((0,0,0,1))
        if east and abs(v)>3: head-=1
        for y in range(start,head+1):
            if n and -8.83<=u<=-5.48 and y<=50: continue
            if s and -6.86<=u<=-4.7 and y<=49: continue
            if east and abs(v)<1.76 and y<=51: continue
            if west and abs(v)<1.16 and y<=48: continue
            if west and y>=49 and abs(v)<4.0: continue
            mat=rng.choice(STONE)
            if y==start: mat=JOINT
            if y==52: mat=BUFF
            if y==53: mat=DARK
            if n and (-9.8<u<-8.8 or -5.49<u<-4.47) and y<51: mat=FLUTE
            if east and 1.76<abs(v)<2.78 and y<52: mat=FLUTE
            if n and -9.55<u<-4.7 and y==51: mat=ROSETTE
            w.set(x,y,z,mat)
        if head==53:
            slab(w,x,54,z)
        elif rng.random()<.55: slab(w,x,head+1,z,'smooth_sandstone_slab')
    for v in (-4.05,-1.35,1.35,4.05):
        x,z=xy(P3,-10.12,v)
        w.box(x,45,z,x,48,z,ASHLAR)
        ionic(w,-10.12,v,49,52)
        w.set(x,53,z,DARK)
        slab(w,x,54,z)
    # Four columns across the front of the north porch plus two returns.
    for u,v in [(-12.35,-11.78),(-9.78,-11.78),(-7.12,-11.78),(-4.52,-11.78),(-12.35,-8.63),(-4.52,-8.63)]:
        ionic(w,u,v,45,51,u>-8)
    for x,z,u,v in cells(P3,-13.46,-12.83,-3.45,-4.98):
        edge=u<-11.85 or u>-4.97 or v<-11.35
        if -8.85<u<-6.8 and -9.9<v<-7.68: continue
        w.set(x,52,z,BUFF if edge else (BAND if (x+z)%2 else ROSETTE))
        if edge: w.set(x,53,z,DARK)
        else: slab(w,x,53,z,'smooth_quartz_slab')
        if edge: slab(w,x,54,z)
    # Six Ionic columns across the open eastern portico. Its roof is lost.
    for j in range(6):
        ionic(w,11.04,(j-2.5)*2.035,47,53,j in (2,4))
    for x,z,u,v in cells(P3,10.12,-5.76,11.91,5.76):
        w.set(x,54,z,BUFF if v<1 else MENDED)
        if abs(v)>3.3: slab(w,x,55,z,'smooth_sandstone_slab')
    # Six south-facing korai, four on the front and two behind. At this scale
    # the plinth, pleated skirt, narrower waist, shoulders, head and headpiece
    # are represented by a succession of shaped blocks.
    for j,(u,v) in enumerate([(-9.16,9.03),(-6.64,9.03),(-4,9.03),(-1.43,9.03),(-9.16,6.59),(-1.43,6.59)]):
        x,z=xy(P3,u,v)
        w.set(x,46,z,BAND)
        w.set(x,47,z,'quartz_pillar')
        w.set(x,48,z,'smooth_quartz_stairs',facing='north',half='top')
        w.set(x,49,z,'sandstone_wall',up=True,north='none',south='none',east='none',west='none')
        w.set(x,50,z,ROSETTE)
    for x,z,u,v in cells(P3,-10.08,4.76,-.55,9.99):
        edge=(u<-8.9 or u>-1.58 or v>8.8)
        w.set(x,51,z,ROSETTE if edge else BAND)
        slab(w,x,52,z,'smooth_quartz_slab' if edge else 'smooth_sandstone_slab')
    # Interior stairs up to the viewing gallery behind the figures.
    for x in (170,171):
        z=max(q for q in range(170,179) if (x-175)*S+(q-168)*C<5.85)
        w.set(x,45,z,'smooth_sandstone_stairs',facing='south')
    fragments(w,P3,[(-8,2.4,'broken',45),(-3.2,-3.1,'capital',45),(4,3.55,'slab',47),
                    (5.6,-3.47,'drum',47)],rng)
    plaque(w,190,43,168,'east',['03  厄瑞克忒翁','东廊六根爱奥尼柱','沿内阶走向北廊','南面为女像柱廊'])
    plaque(w,179,43,177,'south',['03  女像柱廊','四前二后共六尊','面朝南方','现地为复制品'])


def build(w):
    rng=Random(447432)
    parthenon_base(w,rng)
    parthenon_order(w,rng)
    parthenon_naos(w,rng)
    erechtheion(w,rng)
