"""Surface work, concrete floor and inset service channels."""
import math, random
C=82
F='yuushya:'
GOLD='yellow_concrete'
PALE='white_concrete'
ROAD=F+'asphalt'
DARK='polished_blackstone'
def base(w):
    r=random.Random(1666)
    w.box(0,0,0,176,2,208,'stone')
    w.box(0,3,0,176,3,208,'andesite')
    w.box(0,4,0,176,4,208,'snow_block')
    # Concrete service road wraps the perimeter. Keep natural, drifted shoulders.
    for z in range(9,209):
        a=24+round(1.7*math.sin(.11*z)+r.uniform(-.6,.6))
        b=142+round(1.3*math.sin(.1*z)+r.uniform(-.6,.6))
        if z<18:a,b=50,116
        if z>=152:
            a=max(2,24-2*(z-152))+r.randrange(-1,2)
            b=min(174,142+2*(z-152))+r.randrange(-1,2)
        w.box(a,4,z,b,4,z,ROAD)
        for x in (a-1,a,b,b+1):
            if r.random()<.80:w.set(x,5,z,'snow',layers=r.randrange(1,4))
    # Apron cast in large panels with soft, worn seams.
    for z in range(149,209):
        a=max(9,34-(z-149))
        b=164-a
        for x in range(a,b+1):
            n=(x-2)//10+(z-148)//10*17
            slab=['yuushya:smooth_stonetile','smooth_stone','smooth_stone','yuushya:reinforced_concrete','smooth_stone'][(n*29+n//4)%5]
            if (z-148)%10==0 or (x-2)%10==0:slab='yuushya:stone_with_dot'
            if r.random()<.009:slab='yuushya:park_tile'
            if slab=='yuushya:reinforced_concrete':w.set(x,4,z,slab,facing='north')
            else:w.set(x,4,z,slab)
    for x in (30,134):
        for z in range(33,152):
            w.set(x,4,z,'yuushya:drainage_channel',facing='north')
    for z in (160,198):
        for x in range(16,149):
            if abs(x-82)<15 or x%13==0:continue
            w.set(x,4,z,F+'drainage_channel',facing='east')
    for x in (60,104):
        for z in range(154,209):
            if (z-154)%8<5:w.set(x,4,z,'white_concrete')
    for z in range(155,209):
        if (z-155)%9<6:w.set(C,4,z,GOLD)
    for x in range(18,146):
        if abs(x-C)>24:w.set(x,4,192,GOLD)
    for x in (54,110):
        for z in (157,168,179,190,201):
            w.set(x,4,z,'ochre_froglight')
            for dx in (-1,1):w.set(x+dx,4,z,'polished_deepslate')
    # The inner glazed concrete is deliberately quieter than the apron.
    w.box(32,4,32,132,4,152,PALE)
    for x in range(34,132):
        for z in range(33,152):
            h=(x-2)//8*73+(z-4)//8*23
            if (x-2)%8==0 or (z-4)%8==0:
                w.set(x,4,z,F+'white_worn_concrete',facing='north' if x%8==2 else 'east')
            elif h%11 in (0,1):
                w.set(x,4,z,F+'smooth_marble')
            elif h%11 in (4,5):
                w.set(x,4,z,'rechiseled:iron_block_pulverized')
    # Grated twin trenches, side clearance dashes and rear transverse channel.
    for s in (-1,1):
        for z in range(40,152):
            if (z-39)%10:
                for t in (21,22):
                    w.set(C+s*t,4,z,F+'drain',facing='north')
            if (z+1)%6<3:w.set(C+s*26,4,z,GOLD)
        for x in range(C-22,C+23):
            if x%10:w.set(x,4,40,F+'drain',facing='east')
            if x%6<3:w.set(x,4,37,GOLD)
    for x in range(44,121):
        for z in (151,153):
            w.set(x,4,z,'polished_deepslate' if abs(C-x)>20 else F+'drainage_channel',**({} if abs(C-x)>20 else {'facing':'east'}))
    # One ring without small gaps at diagonal octants.
    for i in range(1440):
        a=math.tau*i/1440
        w.set(C+round(17*math.cos(a)),4,92+round(17*math.sin(a)),GOLD)
    for x,z in [(x,z) for x in (70,94) for z in (67,117)]+[(75,86),(89,98)]:
        for i in range(-2,3):
            for j in range(-2,3):
                n=max(abs(i),abs(j))
                b=('red_concrete' if (i,j)!=(0,0) else 'red_terracotta') if n<2 else (('black_concrete' if (i+j)%2==0 else GOLD) if abs(i)==2 else 'smooth_stone')
                w.set(x+i,4,z+j,b)
    # Keep placement explicit within the envelope and across the open entry.
    w.cut("hall",32,5,32,132,34,152)
    for i in range(35,43):
        d=min(50,25+(42-i)*4)
        w.cut("roof_%d"%i,82-d,i,32,82+d,i,152)
    w.cut("apron",40,5,153,124,25,208)
    w.cut("rear",46,5,14,118,7,31)
