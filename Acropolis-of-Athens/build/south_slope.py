"""South slope of the Athenian Acropolis, present-day open-air ruins.

Each of the six footprints is derived from the supplied site-plan image.
Local models of the marble courses, arch fragments and stone drums use seeded
coordinate variation, so the build is reproducible regardless of call order.
"""
from math import hypot, sin, cos, atan2, pi, sqrt, floor

R = 'rechiseled:'
CAP = 'smooth_sandstone'
ASHLAR = R+'sandstone_bricks'
RUBBLE = R+'sandstone_rotated_bricks'
TILE = R+'sandstone_tiles'
FLAG = R+'sandstone_brick_paving'
LIME = R+'sandstone_large_tiles'
MARBLE = R+'quartz_block_tiles'
LINE = R+'quartz_block_rows'
TRIM = 'smooth_quartz'
DRUM = 'quartz_pillar'
SEAT = 'smooth_quartz_slab'
PALE = 'smooth_sandstone_slab'
OLD = 'sandstone_slab'
BROWN = 'mud_bricks'
SLATE = 'polished_andesite'
STONE = 'stone'
WARM = 'cut_sandstone'
FLOOR = 'packed_mud'
ROCK = 'tuff'
COBBLE = 'andesite'
GRAY = 'polished_tuff'
SOIL = 'coarse_dirt'
PAVE = (CAP,CAP,CAP,CAP,FLAG,LIME,TILE,CAP,'sandstone')
MASONS = (ASHLAR,ASHLAR,ASHLAR,RUBBLE,WARM,'sandstone',RUBBLE,LIME)
WORN = (LIME,LIME,FLAG,ASHLAR,'sandstone',CAP,SLATE,FLAG)
SPOIL = (SOIL,SOIL,FLOOR,FLOOR,'dirt',SOIL,'grass_block',FLOOR)
INSCRIPTIONS = {
    15:(32,328,('希罗德·阿提库斯','剧场','Herodeion')),
    16:(151,329,('欧迈尼斯柱廊','','Stoa of Eumenes')),
    17:(198,304,('阿斯克勒皮翁','医神圣所','Asklepieion')),
    18:(265,344,('狄俄倪索斯剧场','','Dionysos')),
    19:(366,334,('伯里克利音乐厅','遗址','Perikles')),
    20:(318,366,('狄俄倪索斯圣所','神庙遗址','Dionysos')),
}


def rng(x,z,s=0):
    a=((x*99425911)^(z*6617837)^(s*7919))&0xffffffff
    a=((a^(a>>16))*0x45d9f3b)&0xffffffff
    return (a^(a>>16))&0xffffffff


def stone(x,z,palette=MASONS,s=0):
    return palette[rng(x,z,s)%len(palette)]


def hline(w,x,z,xx,zz,b,y=5,**props):
    w.box(x,y,z,xx,y,zz,b,**props)


def plaque(w,no):
    x,z,lines=INSCRIPTIONS[no]
    hline(w,x-1,z,x+1,z+2,FLAG)
    w.set(x,6,z,'chiseled_sandstone')
    w.set(x,7,z,'smooth_sandstone')
    w.set(x,8,z,PALE,type='bottom')
    w.sign(x,7,z+1,'south',[f'[{no}]',*lines],wood='warped',color='white',glow=True)


def arch(w,x,z,Z,base,spring,r,trim=CAP):
    """Cut through a wall, inserting projected limestone voussoirs."""
    for u in range(-r,r+1):
        high=spring+int(sqrt((r+0.48)**2-u*u))
        w.air(x+u,base,z,x+u,high,Z)
        for t in (z,Z):
            if w.get(x+u,high+1,t)!='minecraft:air':
                w.set(x+u,high+1,t,WARM if u else TRIM)
                if abs(u)==r:
                    w.set(x+u,high,t,'smooth_sandstone_stairs',half='top',facing='east' if u>0 else 'west')
    for d in (-1,1):
        for t in (z,Z):
            p=x+d*(r+1)
            if w.get(p,spring,t)!='minecraft:air':
                w.set(p,spring,t,trim)
                w.set(p,base,t,trim)


def herodeion(w):
    # The half-height courses form continuous walkable radial paths. Two
    # landings and nine radiating stair aisles divide the bright restored bowl.
    cx,cz=53,310
    for x in range(18,89):
        for z in range(274,312):
            u,v=x-cx,cz-z
            r=hypot(u,v)
            ang=atan2(u,max(.01,v))
            if r>34.7: continue
            if r<10.35:
                p=MARBLE if int(r+0.4) not in (4,9) else SLATE
                if r<1.6: p=LINE
                w.set(x,5,z,p)
                continue
            if r>32.2:
                peak=20+round(1.25*sin(ang*6)+.8*sin(ang*11))
                if r<33.7:
                    w.box(x,6,z,x,peak,z,ASHLAR)
                    for y in range(17,peak+1):
                        w.set(x,y,z,stone(x,z,s=y))
                    w.set(x,peak+1,z,PALE if rng(x,z)%5 else OLD,type='bottom')
                else:
                    w.box(x,6,z,x,15,z,RUBBLE)
                    for y in range(6,17):
                        w.set(x,y,z,stone(x,z,s=y))
                    w.set(x,17,z,WARM)
                continue
            k=int(r-10.35)
            steps=min(10,k+1)+max(0,k-11)
            y=5+steps//2
            if y>=6:w.box(x,6,z,x,y,z,ASHLAR)
            side=abs(ang-round(ang/(pi/10))*(pi/10))*r<.84
            walkway=10<=k<=11 or k>=20
            if steps%2:
                b='smooth_stone_slab' if side else PALE if walkway else SEAT
                w.set(x,y+1,z,b,type='bottom')
            else:
                b=SLATE if side else LIME if walkway else MARBLE if rng(x,z)%4 else TRIM
                w.set(x,y,z,b)
            if v<=0:
                for h in range(6,y+1): w.set(x,h,z,stone(x,z,s=h))
    # Stone stage and thin pale lip on either side of the central stair.
    for x in range(14,88):
        for z in range(312,325):
            w.set(x,5,z,stone(x,z,PAVE))
    hline(w,36,312,69,316,FLAG,6)
    for x in range(36,70):
        w.set(x,6,312,'smooth_quartz_stairs' if 50<=x<=56 else TRIM,**({'facing':'south'} if 50<=x<=56 else {}))
    hline(w,50,316,56,316,'smooth_quartz_stairs',6,facing='north')
    for x in (37,69):
        for z in range(313,317): w.set(x,6,z,LINE)
    # Three tiers of broken arcades. The crown falls away on the wings.
    for x in range(14,88):
        d=abs(x-53)
        end=27 if d<19 else 23 if d<27 else 18
        if x<22: end-=max(0,22-x)//2
        if d<17: end+=2
        if x in range(40,44) or x in range(63,66): end-=2
        end+=int(sin(x*.85)+.45*sin(x*2.1))
        if x==14: end=12
        if x>84: end-=2*(x-84)
        for y in range(6,end+1):
            b=stone(x,y,MASONS,4)
            if y in (6,14,22): b=WARM
            w.box(x,y,317,x,y,319,b)
            if y<end-1 and (x-17)%8==0:
                for z in (316,320):
                    w.set(x,y,z,stone(x,y,s=z))
        if rng(x,317)%4: w.box(x,end+1,317,x,end+1,319,OLD,type='bottom')
    for x in (21,29,37,45,53,61,69,77,85):
        if x==85: continue
        if x in (21,37,53,69,77):
            arch(w,x,317,319,6,10,3 if x==53 else 2)
        else:
            arch(w,x,317,319,8,10,1)
        if x not in (21,77):
            arch(w,x,317,319,15,18,2)
        else:
            arch(w,x,317,319,14,15,1)
        if 37<=x<=69: arch(w,x,317,319,23,25,1)
    for x in (17,25,33,41,49,57,65,73,81):
        for z in (316,320):
            w.box(x,6,z,x,8,z,WARM)
            w.set(x,9,z,'chiseled_sandstone')
            for y in (14,22):
                if w.get(x,y,318)!='minecraft:air':
                    w.set(x,y,z,CAP)
    # Weathered subsidiary entrance walls preserve clear cross-aisles.
    for a,b in ((15,33),(73,86)):
        for x in range(a,b+1):
            y=12+round(sin(x*.5)*1.5)
            w.box(x,6,313,x,y,314,stone(x,313))
            w.set(x,y+1,314,PALE,type='bottom')
        for x in ((21,29) if a==15 else (77,83)):
            arch(w,x,313,314,6,8,2 if x!=83 else 1)
    for d in (-1,1):
        x=53+d*18
        w.box(x,6,313,x,13,316,ASHLAR)
        w.box(x,14,315,x,16,317,ASHLAR)
        for z in (313,314,315,316): w.set(x,10,z,CAP)
    # Traces of the postscaenium in the forecourt.
    for x in range(36,70):
        if abs(x-53)<4: continue
        w.set(x,6,324,stone(x,324))
        if x%4==0: w.set(x,7,324,PALE,type='bottom')
    for x in (36,69):
        for z in (321,322,323):
            w.set(x,6,z,LIME)
    plaque(w,15)


def stoa(w):
    """Retaining arcades and low traces of the two longitudinal stylobates."""
    for x in range(91,229):
        shift=(x-91)//55
        for z in range(310+shift,326+shift):
            b=stone(x,z,PAVE) if 312+shift<=z<=324+shift else stone(x,z,WORN)
            w.set(x,5,z,b)
        for z in (318+shift,325+shift):
            w.set(x,5,z,WARM)
        # Three physically staggered lengths of masonry follow the site plan.
        z=310+shift
        h=13 if 110<=x<=190 else 8+round(2.2*sin(x*.21))+int(rng(x,0)%2)
        h=max(7,h)
        for y in range(6,h+1):
            w.box(x,y,z,x,y,z+1,stone(x,y,s=z))
            if y==h and rng(x,z)%3==0: w.set(x,h+1,z,PALE,type='bottom')
    for i in range(17):
        x=95+i*8
        z=310+(x-91)//55
        preserved=2<=i<=11
        if preserved:
            for u in range(-4,5):
                h=14+int(rng(x+u,z)%3==0)
                for y in range(6,h+1):
                    w.box(x+u,y,z+2,x+u,y,z+3,stone(x+u,y,s=7))
                w.set(x+u,h+1,z+2,OLD,type='bottom')
            arch(w,x,z+2,z+3,6,9,3)
        else:
            for u in (-4,4):
                height=7+rng(x+u,z)%4
                w.box(x+u,6,z+2,x+u,height,z+3,ASHLAR)
                w.set(x+u,height+1,z+3,PALE,type='bottom')
        for u in (-4,4): w.set(x+u,6,z+4,LIME)
    for i,x in enumerate(range(93,228,4)):
        z=325+(x-91)//55
        if i%7 not in (2,4): w.set(x,6,z,PALE,type='bottom')
        if i%5==1 or i%11==0:
            w.set(x,6,z,LIME)
            w.set(x,7,z,DRUM,axis='y')
            if i%3: w.set(x,8,z,OLD,type='bottom')
        if i%2==1:
            w.set(x,6,z-7,stone(x,z,WORN))
            if i%3==0: w.set(x,7,z-7,PALE,type='bottom')
    plaque(w,16)


def local(x,z,a):
    c,s=cos(a*pi/180),sin(a*pi/180)
    def place(u,v):
        return round(x+c*u-s*v),round(z+s*u+c*v)
    return place


def pad(w,p,x1,z1,x2,z2,y=5,palette=WORN):
    # Oversample rotated fills. Duplicates are resolved by world coordinates.
    for i in range(2*x1,2*x2+1):
        for j in range(2*z1,2*z2+1):
            x,z=p(i/2,j/2)
            w.set(x,y,z,stone(x,z,palette,s=y))


def trace(w,p,x1,z1,x2,z2,h=2,y=6,breaks=8):
    n=max(1,abs(x2-x1),abs(z2-z1))*3
    for i in range(n+1):
        x,z=p(x1+(x2-x1)*i/n,z1+(z2-z1)*i/n)
        q=rng(x,z,y)
        if q%breaks==0 and i not in (0,n):continue
        height=1+(q>>8)%h
        for j in range(height):
            w.set(x,y+j,z,stone(x,z,WORN,s=j))
        if (q//3)%4==0: w.set(x,y+height,z,OLD,type='bottom')


def perimeter(w,p,u,v,a,b,h=2,y=6):
    for i in (u,a): trace(w,p,i,v,i,b,h,y)
    for j in (v,b): trace(w,p,u,j,a,j,h,y)


def drum(w,x,z,y,h=1,full=False):
    w.set(x,y,z,CAP if h<3 else MARBLE)
    if h>=1:
        for dy in range(1,h+1):
            w.set(x,y+dy,z,DRUM,axis='y')
        w.set(x,y+h+1,z,SEAT if full else PALE,type='bottom')
    if full:
        w.set(x,y+h+1,z,'chiseled_quartz_block')
        hline(w,x-1,z,x+1,z,SEAT,y+h+2,type='top')


def asklepieion(w):
    # Small western courtyard and the long, partly re-erected Doric stoa.
    west=local(184,288,-6)
    pad(w,west,-9,-5,9,5,palette=SPOIL)
    perimeter(w,west,-9,-5,9,5)
    trace(w,west,-2,-4,-2,4,1)
    for x in (-7,-4,4,7):
        a,b=west(x,-3)
        drum(w,a,b,6,rng(a,b)%2)
    p=local(217,289,-13)
    pad(w,p,-17,-10,17,10,palette=SPOIL)
    pad(w,p,-16,-10,16,-3,6)
    pad(w,p,-16,-10,16,-6,7,PAVE)
    for i in (-16,16): trace(w,p,i,-10,i,-3,3,7,9)
    trace(w,p,-16,-10,16,-10,5,8,12)
    for i in range(-15,16,3):
        x,z=p(i,-6)
        height=7 if -6<=i<=6 else rng(x,z)%4
        drum(w,x,z,8,height,full=height==7)
    for i in range(-15,16,3):
        x,z=p(i,-4)
        w.set(x,7,z,PALE,type='bottom')
    # A short run of surviving entablature, deliberately stopping mid-stoa.
    pad(w,p,-7,-6,7,-6,17,(TRIM,TRIM,LINE))
    pad(w,p,-7,-6,7,-6,18,(LINE,TRIM))
    for k in range(-6,7,3):
        x,z=p(k,-6)
        w.set(x,18,z,'chiseled_quartz_block')
    pad(w,p,-11,0,1,7,6,PAVE)
    perimeter(w,p,-11,0,1,7,1,7)
    trace(w,p,-5,0,-5,5,1,7)
    for u,v in ((-9,1),(-9,6),(-2,1),(-2,6)):
        x,z=p(u,v)
        drum(w,x,z,7,1)
    pad(w,p,5,0,13,5,6)
    for i in (5,13): trace(w,p,i,0,i,5,1,7)
    trace(w,p,5,0,13,0,2,7)
    for k in range(8):
        x,z=p(6+(k*3)%7,7+k%3)
        w.set(x,6,z,OLD if k%2 else PALE,type='bottom')
    for x in range(195,237):
        for z in range(275,303):
            if w.get(x,7,z)!='minecraft:air' and w.get(x,6,z)=='minecraft:air':
                w.set(x,6,z,LIME)
    plaque(w,17)


def dionysos(w):
    # Axis is rotated towards the south-east. This theatre is more weathered
    # and broader than the restored half-circle at the foot of the west slope.
    cx,cz=301,325
    angle=-23*pi/180
    ca,sa=cos(angle),sin(angle)
    p=local(cx,cz,-23)
    for x in range(240,342):
        for z in range(266,347):
            dx,dz=x-cx,z-cz
            u,v=ca*dx+sa*dz,-sa*dx+ca*dz
            r=hypot(u,v)
            a=atan2(u,-v)
            if r<=13:
                mat=stone(x,z,PAVE)
                if 11.6<=r<12.6 or 8<=r<8.8: mat=SLATE
                elif int(r)%4==0:mat=LIME
                w.set(x,5,z,mat)
                continue
            if abs(a)>1.59 or (x>=325 and z<(x-325)*1.13+290):continue
            if x+z>655 and x>325:continue
            radius=55+3*sin(a*2.7)+.9*sin(a*18)+1.2*sin(a*8)
            if a>1.10:radius-=13*(a-1.10)
            if a<-.95: radius-=8*(-a-.95)
            if r>radius:continue
            # The missing upper courses fragment into little islands of stone.
            k=int((r-13)/1.62)
            threshold=(r-27)/30
            worn=threshold>.02 and (sin(x*.46)+sin(z*.42)+sin((x+z)*.15)+rng(x,z)%70/70)<threshold*2.6-.95
            cut=abs(a-round(a/(pi/13))*(pi/13))*r<.82
            spall=(rng(x,z,2)%17==0 and r>23)
            half=min(13,k+1)+max(0,k-14)
            if k in (13,14):half=14
            if worn and not cut:half=max(0,half-1-(rng(x,z)%2))
            if spall and half>1 and not cut:half-=1
            base=5+half//2
            if base>=6:w.box(x,6,z,x,base,z,stone(x,z))
            if cut:
                mat=CAP
            elif worn:
                mat=stone(x,z,SPOIL)
            elif k<4:
                mat=stone(x,z,(MARBLE,MARBLE,CAP,LINE,TRIM))
            elif k in (13,14):
                mat=SLATE
            else:
                mat=stone(x,z,WORN)
            w.set(x,base,z,mat)
            if half%2:
                slab=SEAT if cut or k<3 else OLD if worn or spall else PALE
                w.set(x,base+1,z,slab,type='bottom')
            if r>=radius-1.2 and rng(x,z)%4:
                w.set(x,base+1,z,stone(x,z))
                if rng(x,z,1)%3==0:
                    w.set(x,base+2,z,OLD,type='bottom')
    # Marble chairs around the orchestra. A larger central throne marks the
    # centreline, flanked by modest first-row seats.
    for t in range(-81,82,6):
        if t in (-3,3):continue
        a=t*pi/180
        x,z=p(12.7*sin(a),-12.7*cos(a))
        face='north' if abs(t)<42 else ('west' if t<0 else 'east')
        w.set(x,6,z,'smooth_quartz_stairs',facing=face)
    for u in (-1,0,1):
        x,z=p(u,-13)
        w.set(x,6,z,TRIM)
        w.set(x,7,z,'smooth_quartz_stairs',facing='north' if not u else ('west' if u<0 else 'east'))
    # Low, carved proscenium and parallel stone-room foundations.
    pad(w,p,-26,8,26,15,palette=PAVE)
    for i in range(-22,23):
        x,z=p(i,8)
        if abs(i)<=2 or 14<=abs(i)<=16:continue
        w.set(x,6,z,TRIM if i%4 else LINE)
        if i%3==0: w.set(x,7,z,'chiseled_quartz_block')
    for u in (-25,-13,-5,5,13,25):
        trace(w,p,u,10,u,15,2)
    trace(w,p,-25,15,25,15,2)
    for u in (-24,-18,-12,-6,6,12,18,24):
        x,z=p(u,10)
        drum(w,x,z,6,1 if u%4 else 0)
    plaque(w,18)


def perikles(w):
    # The covered hall is reduced to earth, retaining courses and column pads.
    p=local(363,293,-40)
    for x in range(326,403):
        for z in range(266,333):
            dx,dz=x-363,z-293
            u=cos(-40*pi/180)*dx+sin(-40*pi/180)*dz
            v=-sin(-40*pi/180)*dx+cos(-40*pi/180)*dz
            if abs(u)>26 or abs(v)>26: continue
            border=min(26-abs(u),26-abs(v))
            seed=rng(x,z)
            mat=stone(x,z,SPOIL)
            if ((int(u+26)%6==0 or int(v+26)%6==0) and seed%7<3): mat=stone(x,z,WORN)
            if border<1.6:
                mat=stone(x,z)
                if seed%6 and (abs(u)>4 or abs(v)<15):
                    w.set(x,6,z,mat)
                    if seed%4==0: w.set(x,7,z,OLD,type='bottom')
            if z<=268 and seed%3: mat=stone(x,z,WORN)
            w.set(x,5,z,mat)
    for u in range(-22,23,6):
        for v in range(-22,23,6):
            x,z=p(u,v)
            if not (267<=z<=332): continue
            seed=rng(x,z,3)
            if seed%7==0:continue
            hline(w,x-1,z-1,x+1,z+1,LIME)
            if seed%5>1:
                hline(w,x,z,x+1,z+1,PALE,6,type='bottom')
                w.set(x,6,z,stone(x,z,WORN))
                if seed%9==0: w.set(x,7,z,DRUM,axis='y')
            elif seed%3: w.set(x,6,z,OLD,type='bottom')
    for x,z in ((361,300),(370,277),(367,269),(385,299),(354,315),(342,282)):
        for t in range(6):
            u,v=x+(t%3),z+t//3
            if rng(u,v)%3 or t%2==0: w.set(u,6,v,stone(u,v))
            if not t%2: w.set(u,7,v,OLD,type='bottom')
    plaque(w,19)


def sanctuary(w):
    p=local(313,342,-23)
    pad(w,p,-26,-3,26,3,palette=PAVE)
    trace(w,p,-26,3,26,3,2)
    trace(w,p,-26,-2,26,-2,1)
    for u in range(-25,26,4):
        x,z=p(u,1)
        drum(w,x,z,6,1 if rng(x,z)%4==0 else 0)
        if u%3==0: w.set(x,7,z,PALE,type='bottom')
    # Distinct old and new temple outlines on the lower terrace.
    for u,v,width,depth in ((-21,8,6,3),(-20,21,8,4)):
        pad(w,p,u-width,v-depth,u+width,v+depth,palette=PAVE)
        perimeter(w,p,u-width,v-depth,u+width,v+depth,h=1)
        trace(w,p,u+width-4,v-depth,u+width-4,v+depth,1)
        for t in (-1,1):
            x,z=p(u+width-1,v+t*(depth-1))
            drum(w,x,z,6,1)
        x,z=p(u-2,v)
        hline(w,x-1,z,x+1,z+1,LIME,6)
        w.set(x,7,z,PALE,type='bottom')
    for u in (0,4,12,18):
        x,z=p(u,8+u%5)
        w.set(x,6,z,stone(x,z,WORN))
        for v in (1,2,3):
            a,b=p(u+v,8+u%5)
            if rng(a,b)%4: w.set(a,6,b,OLD,type='bottom')
    plaque(w,20)


def build(w):
    herodeion(w)
    stoa(w)
    asklepieion(w)
    dionysos(w)
    perikles(w)
    sanctuary(w)
