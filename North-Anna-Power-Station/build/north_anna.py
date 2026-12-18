
"""Lake Anna. An original waterfront Minecraft campus, built in x-east, z-south coordinates."""
from math import sin, cos, sqrt, hypot, pi, ceil
from random import Random
import lodge, galleries

R='rechiseled:'; U='yuushya:'
LIGHT='sea_lantern'; WARM='ochre_froglight'; DARK='polished_deepslate'
METAL=R+'iron_block_reinforced'; RIB=R+'iron_block_smooth'; GRID=R+'iron_block_pipes'
BEAM=R+'netherite_block_beams'; COOL=U+'light_blue_acrylic'; PALE=U+'pale_bricks_0'
COPPER='waxed_cut_copper'; GLASS='cyan_stained_glass'; SAND=R+'sandstone_large_tiles'
STONE=R+'stone_smooth_large_tiles'; TILE=R+'andesite_tiles'; ROOF=R+'stone_big_tiles'
PAPER=R+'quartz_block_tiles'; PINE=R+'spruce_planks_flooring'; OAK=R+'oak_planks_flooring'
RUST='red_terracotta'; TEAL='dark_prismarine'; ROAD=U+'asphalt'; WHITE='white_concrete'
LIMESTONE=U+'sandstone_acrylic'; CLAY=U+'pale_bricks'; RD='red_concrete'

def ring(w,x,y,z,r,material,thick=1,**props):
    n=ceil(r+1)
    for i in range(-n,n+1):
        for k in range(-n,n+1):
            if r+.46-thick < hypot(i,k) <= r+.46:w.set(x+i,y,z+k,material,**props)

def disk(w,x,y,z,r,material,**props):
    for dz in range(-int(r),int(r)+1):
        span=int(sqrt(r*r-dz*dz))
        w.box(x-span,y,z+dz,x+span,y,z+dz,material,**props)

def pole(w,x,z,dx=0,dz=1):
    w.set(x,6,z,DARK)
    w.box(x,7,z,x,10,z,'polished_basalt',axis='y')
    w.box(x,11,z,x+dx*2,11,z+dz*2,BEAM)
    w.set(x+dx*2,10,z+dz*2,WARM)
    w.set(x+dx*2,11,z+dz*2,'polished_blackstone_slab')

def tree(w,x,y,z,h=8,kind='oak',rad=3):
    rng=Random(x*179+z)
    w.box(x,y+1,z,x,y+h-1,z,kind+'_log',axis='y')
    for j in range(5):
        a=j*2.4
        bx=x+round(cos(a)*rad*.62);bz=z+round(sin(a)*rad*.62);by=y+h+rng.randint(-2,1)
        w.line((x,y+h-4,z),(bx,by-1,bz),kind+'_log',axis='z' if j%2 else 'x')
        for i in range(-rad,rad+1):
            for k in range(-rad,rad+1):
                for t in range(-2,3):
                    if (i*i+k*k+1.8*t*t+rng.random()*3<rad*rad+1 and
                        0<=bx+i<=223 and 0<=bz+k<=189 and w.get(bx+i,by+t,bz+k)=='minecraft:air'):
                        w.set(bx+i,by+t,bz+k,kind+'_leaves',distance=1,persistent=True)

def island(w,x,z,r=2,kind='oak',h=8):
    disk(w,x,5,z,r+1,'polished_andesite')
    disk(w,x,5,z,r,'moss_block')
    for a in range(8):
        w.set(x+round(1.5*cos(a*pi/4)),6,z+round(1.5*sin(a*pi/4)),
              ['azalea','flowering_azalea','short_grass','fern'][a%4])
    tree(w,x,5,z,h,kind,3)

def shell(w,x,z,X,Z,roof,base=5,wall=PALE):
    w.box(x,base,z,X,base,Z,STONE)
    w.cut(f'box {x}/{z}',x,base+1,z,X,roof,Z)
    for yy,yy2,b in ((base+1,roof-1,wall),(base+1,base+2,TILE),(roof-1,roof,RIB)):
        for zz in (z,Z):w.box(x,yy,zz,X,yy2,zz,b)
        for xx in (x,X):w.box(xx,yy,z,xx,yy2,Z,b)
    w.box(x+1,roof,z+1,X-1,roof,Z-1,ROOF)
    for xx in (x,X):w.box(xx,base+1,z,xx,roof,z,RIB);w.box(xx,base+1,Z,xx,roof,Z,RIB)

def window(w,x,y,z,X,Y,Z,spacing=5,block=GLASS,frame=BEAM):
    w.box(x,y,z,X,Y,Z,block)
    for i in range(0,1+max(X-x,Z-z),spacing):
        xx=x+i*(x<X);zz=z+i*(z<Z)
        w.box(xx,y,zz,xx,Y,zz,frame)

def seat(w,x,z,n=5,y=5,facing='north'):
    w.box(x,y+1,z,x+n-1,y+1,z,'spruce_stairs',facing=facing)
    for xx in [x-1,x+n]:w.set(xx,y+1,z,'smooth_stone_slab')

def vent(w,x,y,z,n=4):
    w.box(x,y,z,x+n,y+1,z+2,METAL)
    w.box(x,y+1,z,x+n,y+1,z,GRID)
    for i in range(x+1,x+n,2):
        w.set(i,y+2,z+1,R+'netherite_block_indented')
        w.set(i,y+3,z+1,'iron_trapdoor',facing='north')
    w.box(x,y,z+3,x+n,y,z+3,BEAM)

def lakefront(w):
    rand=Random(8840)
    w.box(0,0,0,223,1,189,'stone')
    w.box(0,1,151,223,1,189,'gravel')
    w.box(0,2,0,223,4,150,'dirt')
    w.box(0,5,0,223,5,150,'grass_block')
    for x in range(224):
        edge=156+round(3.25*sin(x/22)+1.6*cos(x/7.5)+1.3*sin(x/43))
        w.box(x,2,151,x,4,edge,'dirt')
        w.box(x,5,151,x,5,edge,'grass_block')
        for z in range(edge-1,edge+3):
            y=5-(z-edge+1)//2
            w.box(x,2,z,x,y,z,rand.choice(('tuff','andesite','cobblestone','gravel','stone')))
            if rand.random()<.23:w.set(x,y+1,z,rand.choice(('tuff_slab','stone_slab','cobblestone_slab')))
        w.box(x,2,edge+3,x,3,189,'water',level=0)
        for z in range(edge+3,edge+8):
            if rand.random()<.18:w.set(x,2,z,rand.choice(('gravel','clay','tuff','stone')))
        for z in range(152,edge-1):
            if rand.random()<.28:w.set(x,6,z,rand.choice(('short_grass','fern','dandelion','cornflower')))
    # The outside lip stops lake water spilling across a superflat plot.
    for x in (0,223):
        w.box(x,2,152,x,3,189,'gravel')
        for z in range(161,189):
            if rand.random()<.33:w.set(x,4,z,'andesite_slab')
    w.box(0,2,189,223,3,189,'gravel')
    w.cut('lake',0,4,151,223,11,189)
    w.box(4,5,142,217,5,148,ROAD)
    w.box(5,5,7,216,5,13,ROAD)
    for x in (5,211):
        w.box(x,5,12,x+6,5,142,ROAD)
        for z in range(14,144,8):w.box(x+3,5,z,x+3,5,z+3,WHITE)
    for z in (10,145):
        for x in range(6,215,8):w.box(x,5,z,x+3,5,z,WHITE)
    w.box(6,5,149,216,5,151,TILE)
    w.box(12,5,140,209,5,141,STONE)
    for x in (32,113,151):
        for xx in range(x,x+9,2):w.box(xx,5,142,xx,5,148,WHITE)
    for x in (15,53,72,94,135,174,201):
        island(w,x,153,2,'birch' if x%2 else 'oak',7+x%3)
    for x in (7,25,46,61,84,104,127,144,166,188,212):
        pole(w,x,150,0,-1)
        seat(w,x+1,151,3)
    for x in (37,117,186):
        end={37:170,117:178,186:169}[x]
        w.box(x-3,5,151,x+3,5,end,PINE)
        w.box(x-7,5,end-3,x+7,5,end+2,OAK)
        for xx in (x-3,x+3):
            for z in range(155,end,5):
                w.box(xx,2,z,xx,6,z,'stripped_spruce_log')
                w.set(xx,7,z,'lantern')
        for xx in (x-7,x+7):
            for z in (end-3,end+2):
                w.box(xx,2,z,xx,6,z,'stripped_spruce_log')
                w.set(xx,7,z,'lantern')
        seat(w,x-5,end-2,4);seat(w,x+2,end-2,4)
        w.box(x-1,5,150,x+1,5,end,TEAL)
    # Low white spray shapes echo the bright bands in the aerial reference.
    for i,x in enumerate((61,76,91)):
        for dx in (-4,4):
            w.box(x+dx,4,164,x+dx,4,181,BEAM)
            for z in (164,169,174,179,181):
                w.box(x+dx,2,z,x+dx,5,z,METAL)
                w.set(x+dx,6,z,'iron_bars')
                w.set(x+dx,7,z,LIGHT)
        w.box(x-4,4,164,x+4,4,164,BEAM)
        for z in range(165,181):
            for dx in (-1,0,1):
                w.set(x+dx,3,z,'white_stained_glass' if rand.random()<.33 else 'light_blue_stained_glass')
                if z%4==1:
                    w.set(x+dx,2,z,LIGHT)
                    w.set(x+dx,4,z,'white_stained_glass_pane',east=True,west=True)
    for x,z,h in [(16,19,8),(22,20,10),(31,19,9),(17,33,9),(29,47,8),(15,55,7),(38,59,8),
                  (55,64,8),(198,24,9),(203,32,10),(200,51,8),(200,62,8),(206,131,7)]:
        tree(w,x,5,z,h,('oak','birch','spruce')[x%3])
    for x in range(20,208,11):
        tree(w,x,5,4,7+(x%4),'spruce' if x%2 else 'oak')
    for x in (41,66,97,130,163,192):pole(w,x,15,0,-1)
    for x in (13,208):
        for z in (25,52,84,113):pole(w,x,z,-1 if x==13 else 1,0)

def great_hall(w):
    shell(w,42,18,193,56,32,wall=COOL)
    for z,d in ((18,-1),(56,1)):
        for x in (55,77,99,121,143,165,187):
            w.box(x,6,z,x,31,z,PALE)
            w.box(x-1,6,z+d,x+1,29,z+d,METAL)
            w.box(x,10,z+d,x,27,z+d,'gray_stained_glass')
            for y in (11,16,21,26):w.set(x,y,z+d,BEAM)
        for x in range(45,184,11):
            window(w,x,8,z,x+5,11,z,3,'gray_stained_glass',RIB)
        w.box(42,30,z,193,31,z,WHITE)
        w.box(42,32,z+d,193,32,z+d,METAL)
    for x in (42,193):
        for z in range(20,54,8):
            w.box(x,7,z,x,30,z,RIB)
            window(w,x,22,z+1,x,27,z+6,3)
    for x in range(45,192,12):
        w.box(x,32,21,x+5,32,52,'light_gray_stained_glass')
        for z in range(21,53,6):w.box(x,32,z,x+5,32,z,METAL)
    for x in (55,77,99,121,143,165,187):
        for z in (20,54):
            w.box(x,6,z,x,31,z,METAL)
            w.box(x,6,z,x,8,z,DARK)
        w.box(x,29,20,x,29,54,BEAM)
        for z in (25,35,45):
            w.box(x-1,28,z,x+1,28,z+1,LIGHT)
    for x in (58,89,125,155,178):vent(w,x,33,24,6)
    for x in (49,82,115,148,181):
        w.box(x,33,49,x+7,33,50,GRID)
        w.box(x,34,49,x+7,34,50,METAL)
    for x,z in ((51,22),(84,49),(137,21),(186,49)):
        w.box(x,33,z,x,36,z,'iron_bars')
        w.set(x,37,z,'end_rod',facing='up')
    for a,b in ((114,122),(163,169)):
        w.air(a,6,55,b,12,58)
        w.box(a-1,13,56,b+1,13,59,BEAM)
        w.box(a,12,58,b,12,58,WARM)
        w.box(a,5,55,b,5,62,STONE)
    w.air(41,6,34,43,12,40)
    w.box(40,13,33,42,13,41,BEAM)
    w.box(11,5,34,43,5,40,TILE)
    for x in (20,31,39):
        w.set(x,5,37,WHITE)
    galleries.build(w)

def workers(w):
    shell(w,12,70,62,139,26,wall=SAND)
    for f in (5,12,19):
        for z in (70,139):
            for x in range(14,60,8):
                window(w,x,f+2,z,x+6,f+5,z,4,'light_gray_stained_glass',DARK)
        for x in (12,62):
            for z in range(72,137,8):
                window(w,x,f+2,z,x,f+5,min(z+6,138),4,'light_gray_stained_glass',DARK)
        for z in (70,139):w.box(12,f+6,z,62,f+6,z,RUST if f==12 else PALE)
        for x in (12,62):w.box(x,f+6,70,x,f+6,139,RUST if f==12 else PALE)
    for x in (12,22,32,42,52,62):
        w.box(x,6,140,x,25,140,PALE)
    for x in (19,49):
        for z in (80,100,125):vent(w,x,27,z,5)
    w.box(30,26,91,44,26,112,'light_blue_stained_glass')
    for x in range(30,45,4):w.box(x,26,91,x,26,112,RIB)
    for z in range(91,113,7):w.box(30,26,z,44,26,z,RIB)
    for z in (70,139):
        w.air(34,6,z,40,10,z)
        w.box(32,11,z-1,42,11,z+2,TEAL)
        w.box(35,10,z,39,10,z,WARM)
    w.air(62,6,90,62,10,96)
    w.box(33,5,139,41,5,141,STONE)
    w.box(33,5,61,41,5,71,STONE)
    w.box(62,5,90,72,5,96,STONE)
    w.box(33,5,60,172,5,64,TILE)
    for z in (89,97):w.box(62,6,z,65,10,z,'light_gray_stained_glass')
    w.box(62,11,89,65,11,97,TEAL)
    w.sign(37,11,142,'south',['维护中心','食堂 · 宿舍'],wood='warped')
    lodge.build(w)

def canopy(w,x,z,material,top=48):
    # A shell with a true curved cap. A second inward skin closes the stepping at its crown.
    r=21.25
    w.cut('atrium '+str(x),x-21,6,z-21,x+21,top,z+21)
    rng=Random(224+x)
    disk(w,x,5,z,r+.75,STONE)
    for dy in range(0,top-5):
        y=6+dy
        height=max(0,y-27)
        size=sqrt(max(0,r*r-height*height))
        inner=sqrt(max(0,(r-1.38)**2-height*height))
        wide=1 if y in (6,7,26) else 0
        for i in range(-22,23):
            for j in range(-22,23):
                d=hypot(i,j)
                if (inner==0 or d>=inner) and d<=size+wide:
                    block=material
                    if y in (6,7):block=TILE
                    elif y in (16,26):block=U+'square_brick' if y==16 else U+'wore_metal'
                    elif y in (34,41):block=U+'square_brick'
                    elif rng.random()<.025:block=U+'square_brick'
                    w.set(x+i,y,z+j,block)
    for x1,z1 in ((x-8,z),(x+8,z),(x,z-8),(x,z+8)):
        w.box(x1,46,z1,x1,51,z1,'iron_bars')
        w.set(x1,52,z1,'end_rod',facing='up')
    w.box(x,48,z,x,52,z,'iron_bars')
    w.set(x,53,z,'end_rod',facing='up')
    w.set(x,53,z,METAL);w.set(x,54,z,'redstone_torch')
    # Ring of inward spotlights.
    for i in range(16):
        t=i*pi/8;xx=x+round(18*cos(t));zz=z+round(18*sin(t))
        w.box(xx,15,zz,xx,34,zz,'chain',axis='y')
        w.box(xx,14,zz,xx,15,zz,WARM)
        w.set(xx,13,zz,'polished_blackstone_slab',type='top')
        w.set(xx,5,zz,LIGHT)
    for d in (-1,1):
        w.air(x-3,6,z+19*d,x+3,12,z+22*d)
        w.box(x-4,13,z+20*d,x+4,13,z+22*d,TEAL)
        w.box(x-2,12,z+21*d,x+2,12,z+21*d,LIGHT)
        w.box(x-3,5,z+18*d,x+3,5,z+24*d,STONE)
        w.air(x+19*d,6,z-3,x+22*d,11,z+3)
        w.box(x+20*d,12,z-4,x+22*d,12,z+4,TEAL)
        w.box(x+21*d,11,z-2,x+21*d,11,z+2,LIGHT)
    for i in (11,14,17):
        ring(w,x,5,z,i,TEAL if i!=14 else COPPER)
    for i in range(4):
        for direction in (-1,1):
            u=x+direction*(11+i)
            for s in (-1,1):
                v=z+8*s
                w.set(u,6,v,'spruce_stairs',facing='north' if s<0 else 'south')
                w.set(u,5,v,OAK)
    for i in (-1,1):
        w.box(x-2,5,z+11*i,x+2,5,z+20*i,TILE)
        w.box(x+11*i,5,z-2,x+20*i,5,z+2,TILE)

def installations(w):
    # West chamber has an indoor tree reaching almost to the dome springline.
    x,z=90,84
    canopy(w,x,z,LIMESTONE)
    disk(w,x,5,z,10,'moss_block')
    ring(w,x,5,z,10,TEAL)
    ring(w,x,5,z,9,'water',2,level=0)
    ring(w,x,4,z,9,'prismarine_bricks',2)
    disk(w,x,5,z,6,'grass_block')
    for d in (-1,1):
        w.box(x-1,5,z+d*6,x+1,5,z+d*10,OAK)
    for t in range(8):
        a=t*pi/4
        xx=x+round(5*cos(a));zz=z+round(5*sin(a))
        w.set(xx,6,zz,'flowering_azalea')
        w.set(xx,5,zz,'moss_block')
    for xx in (x-1,x,x+1):
        for zz in (z-1,z,z+1):
            w.box(xx,6,zz,xx,17,zz,'dark_oak_log')
    rng=Random(270)
    for i in range(19):
        a=i*2.4;h=rng.randint(19,29);r=rng.randint(5,10)
        xx=x+round(r*cos(a));zz=z+round(r*sin(a))
        w.line((x,12+i//4,z),(xx,h,zz),'dark_oak_log',axis='x' if i%2 else 'z')
        w.line((x,13+i//4,z),(xx,h+1,zz),'dark_oak_log',axis='y')
        for ii in range(-4,5):
            for jj in range(-4,5):
                for dy in range(-2,4):
                    if ii*ii+jj*jj+2.3*dy*dy+rng.random()*5<20:
                        w.set(xx+ii,h+dy,zz+jj,'flowering_azalea_leaves' if rng.random()<.16 else 'azalea_leaves',persistent=True,distance=1)
        w.box(xx,h-4,zz,xx,h-2,zz,'chain')
        w.set(xx,h-5,zz,'lantern',hanging=True)
    for i in range(7):
        a=i*pi/3.5
        w.set(x+round(8*cos(a)),4,z+round(8*sin(a)),LIGHT)
    # East chamber is an abstract hanging mobile of three tilted luminous orbits.
    x,z=151,84
    canopy(w,x,z,LIMESTONE)
    disk(w,x,5,z,10,BEAM)
    disk(w,x,5,z,8,TEAL)
    ring(w,x,5,z,7,LIGHT)
    disk(w,x,5,z,4,'blue_ice')
    for i in range(12):
        a=i*pi/6
        xx=x+round(9*cos(a));zz=z+round(9*sin(a))
        w.set(xx,6,zz,'polished_blackstone_slab')
        w.set(xx,5,zz,LIGHT)
    for i in range(3):
        radius=(13,11,9)[i]
        ro=i*pi/3
        for q in range(360):
            t=q*pi/180;dx=radius*cos(t);dz=radius*sin(t)*.58
            xx=x+round(cos(ro)*dx-sin(ro)*dz);zz=z+round(sin(ro)*dx+cos(ro)*dz)
            yy=22+round(.81*radius*sin(t))
            w.set(xx,yy,zz, (WARM, LIGHT, 'verdant_froglight')[i] if q%22<6 else (COPPER,TEAL,METAL)[i])
            if q==90:
                stop=27+int(sqrt(21**2-(xx-x)**2-(zz-z)**2))
                w.box(xx,yy+1,zz,xx,stop,zz,'chain')
    for h in range(-5,6):
        disk(w,x,22+h,z,sqrt(26-h*h),'pearlescent_froglight' if h%3==0 else 'ochre_froglight')
    w.box(x,27,z,x,47,z,'chain')
    for i in range(8):
        xx=x+round(15*cos(pi/8+i*pi/4));zz=z+round(15*sin(pi/8+i*pi/4))
        w.box(xx,6,zz,xx,7,zz,BEAM)
        w.set(xx,8,zz,'amethyst_cluster',facing='up')
        w.set(xx,7,zz,'amethyst_block')
    for cx,msg in ((90,'穹顶 A · 树庭'),(151,'穹顶 B · 星环')):
        w.sign(cx,13,107,'south',[msg,'LAKE ANNA'],wood='warped')
        w.box(cx-3,5,57,cx+3,5,63,STONE)
        w.box(cx-3,5,106,cx+3,5,110,STONE)
    w.box(63,5,81,69,5,95,TILE)
    w.box(111,5,81,130,5,87,TILE)
    w.box(172,5,81,200,5,87,TILE)
    w.box(113,5,56,122,5,110,STONE)
    w.box(115,5,57,119,5,110,PAPER)
    for z in range(60,108,6):
        for xx in (114,120):w.set(xx,5,z,LIGHT)
    for z in (67,75,93,101):
        pole(w,123,z,-1,0)
        w.box(111,5,z-1,112,5,z+1,'moss_block')
        w.box(111,6,z-1,112,6,z+1,'flowering_azalea_leaves',persistent=True)
    w.box(66,5,107,199,5,110,STONE)

FONT={
    'N':('10001','11001','11001','10101','10011','10011','10001'),
    'O':('01110','10001','10001','10001','10001','10001','01110'),
    'R':('11110','10001','10001','11110','10100','10010','10001'),
    'T':('11111','00100','00100','00100','00100','00100','00100'),
    'H':('10001','10001','10001','11111','10001','10001','10001'),
    'A':('01110','10001','10001','11111','10001','10001','10001'),
}
def letterboard(w,x,y,z,words):
    w.box(x-1,y-1,z,x+54,y+7,z,TEAL)
    w.box(x-1,y+8,z-1,x+54,y+8,z,'polished_blackstone_slab')
    for xx in range(x,x+54,9):w.box(xx,17,z-1,xx,19,z-1,BEAM)
    u=0
    for c in words:
        if c==' ':
            u+=1
            continue
        for j,row in enumerate(FONT[c]):
            for k,pixel in enumerate(row):
                if pixel=='1':w.set(x+u+k,y+6-j,z+1,WARM)
        u+=6

def forum(w):
    # Double-height lakeside reception and miniature topographic artwork.
    shell(w,73,111,130,138,17,wall=SAND)
    for z in (111,138):
        window(w,74,7,z,129,14,z,5,'light_blue_stained_glass',TEAL)
        w.air(113,6,z,122,11,z)
        w.box(112,12,z,123,12,z,TEAL)
    w.air(73,6,121,73,10,126)
    w.air(130,6,121,130,10,126)
    for z in (111,138):
        w.box(74,15,z,129,15,z,RUST)
    w.box(74,5,112,129,5,137,PAPER)
    for xx in (78,87,96,105,112,123,128):
        w.box(xx,6,137,xx,16,137,RIB)
        w.box(xx,6,112,xx,16,112,RIB)
        w.box(xx,15,113,xx,15,136,RIB)
        for zz in (115,122,132):w.box(xx,14,zz,xx,14,zz+2,WARM)
    w.box(114,5,110,121,5,141,STONE)
    for xx in (114,121):w.box(xx,5,111,xx,5,141,TEAL)
    w.box(109,12,138,126,12,141,TEAL)
    w.box(111,11,140,124,11,140,LIGHT)
    w.box(110,6,140,110,11,140,METAL)
    w.box(125,6,140,125,11,140,METAL)
    letterboard(w,75,13,139,'NORTH ANNA')
    w.box(76,11,139,109,11,139,TEAL)
    for dx in (81,105):
        for dz in (115,134):
            w.box(dx-1,6,dz-1,dx+1,6,dz+1,TEAL)
            w.set(dx,7,dz,U+'potted_evergreen',facing='south')
    for z in (118,130):
        seat(w,79,z,6,5,'north' if z==118 else 'south')
        w.box(78,5,z-1,86,5,z+1,OAK)
    for x in (88,90,92,94,96,98,100):
        w.box(x,6,135,x,7,135,TEAL)
        w.set(x,8,135,'smooth_quartz_slab')
    for x in (89,93,97):
        w.set(x,8,135,U+'monitor_with_keyboard_and_mouse',facing='north',form=0)
        w.set(x,6,133,U+'office_chair_black_wool',facing='south')
    w.sign(94,7,136,'south',['湖畔接待处','INFORMATION'],wood='warped')
    # Relief model of the lake with contour-like, luminous edges in the forum.
    for x in range(88,107):
        for z in range(117,130):
            d=hypot((x-97)*.75,z-123)
            if d<6.9:
                w.set(x,6,z,TEAL)
                w.set(x,7,z,STONE if d>6 else 'blue_stained_glass' if sin(x*.47)+cos(z*.55)>.25 else 'moss_block')
                if d<5.7 and sin(x*.47)+cos(z*.55)<-.6:w.set(x,8,z,'azalea')
                if d<6 and (x+z)%4==0:w.set(x,6,z,LIGHT)
    for x,y,z,face,lines in ((110,8,124,'east',['← 树庭 · 星环','↑ 展馆 · 机库','→ 湖景监控室']),
                            (126,8,126,'west',['监控室 →','会议室 →']),
                            (77,8,120,'east',['员工中心','← 西侧步道'])):
        w.box(x,6,z,x,9,z,TEAL)
        w.sign(x+(1 if face=='east' else -1),y,z,face,lines,wood='warped')
        w.set(x,10,z,LIGHT)
    for z in (114,133):
        w.box(124,5,z-1,128,5,z+1,OAK)
        seat(w,124,z,4,5,'south' if z==133 else 'north')
    w.box(110,17,114,126,17,135,'light_blue_stained_glass')
    for z in (115,121,127,133):w.box(110,17,z,126,17,z,TEAL)
    for x in (80,94):vent(w,x,18,115)
    w.box(63,5,121,72,5,126,TILE)
    w.box(65,5,95,70,5,141,TILE)
    for z in (114,133):
        w.box(65,6,z,69,6,z,'flowering_azalea_leaves',persistent=True)

def studio(w):
    shell(w,133,111,187,138,18,wall=SAND)
    w.box(133,15,138,187,16,138,RUST)
    w.box(187,15,111,187,16,138,RUST)
    w.box(134,5,112,186,5,137,TILE)
    w.box(134,5,131,186,5,135,STONE)
    for x in (138,145,152,159,166,173,180):
        window(w,x,8,138,x+5,12,138,3,'gray_stained_glass')
    for z in (114,123,131):window(w,187,8,z,187,12,z+5,3)
    for x in (134,164,185):
        w.box(x,6,112,x,17,112,METAL)
    w.box(165,6,112,165,17,137,PALE)
    w.air(165,6,130,165,10,135)
    w.air(133,6,121,133,10,126)
    w.box(130,5,121,133,5,126,STONE)
    w.box(130,11,120,133,11,127,BEAM)
    w.box(130,6,120,133,10,120,GLASS)
    w.box(130,6,127,133,10,127,GLASS)
    w.air(150,6,138,156,10,138)
    w.box(150,5,138,156,5,141,TILE)
    w.box(148,11,138,158,11,141,TEAL)
    w.box(149,10,140,157,10,140,LIGHT)
    w.sign(153,11,142,'south',['监控室','LAKE VIEW'],wood='warped')
    # Graphic art screens, independent of any real equipment.
    w.box(136,7,112,162,15,112,BEAM)
    for m in range(3):
        for n in range(2):
            for u in range(7):
                for v in range(3):
                    xx=137+m*9+u;y=8+n*4+v
                    hue=('cyan','light_blue','blue','green')[(m+n)%4]
                    c=LIGHT if (u==1 and v==2) else hue+'_concrete' if v<=round(1+sin(.95*u+m+n)*.9) else U+'black_acrylic'
                    w.set(xx,y,113,c)
    w.box(135,6,114,163,6,114,TEAL)
    for x in range(137,161,4):w.set(x,7,114,'end_rod',facing='up')
    for row in range(3):
        for m in range(3):
            a=137+m*9;z=118+row*5+(m!=1)
            w.box(a,6,z,a+5,6,z,BEAM)
            w.box(a,7,z,a+5,7,z,METAL)
            for u in (1,4):
                w.set(a+u,8,z,U+'monitor_with_keyboard_and_mouse',facing='south',form=0)
                w.set(a+u,6,z+2,U+'office_chair_black_wool',facing='north')
            w.set(a,8,z,U+'pc_case',facing='south')
            w.set(a+3,8,z,'light_weighted_pressure_plate')
            w.set(a+5,7,z,'cyan_concrete')
    for z in (115,122,130,135):
        w.box(135,16,z,185,16,z,BEAM)
        for x in (137,146,155,169,178):w.box(x,15,z,x+5,15,z,LIGHT)
    # Meeting room, shelves and chart wall in the eastern studio.
    w.box(172,5,116,181,5,129,TEAL)
    w.box(175,6,117,177,6,127,'stripped_dark_oak_log',axis='z')
    w.box(174,7,117,178,7,127,OAK)
    for z in range(118,128,2):
        for xx,facing in ((172,'east'),(180,'west')):w.set(xx,6,z,U+'office_chair_black_wool',facing=facing)
        w.set(175,8,z,U+'laptop',facing='west',form=0)
        w.set(177,8,z,U+'laptop',facing='east',form=0)
    w.box(170,7,112,182,13,112,DARK)
    w.box(171,8,112,181,12,112,'light_blue_concrete')
    for xx in range(171,182):
        w.set(xx,8+(xx*2)%5,113,'pearlescent_froglight')
    w.box(166,6,113,166,10,124,'bookshelf')
    for x,z in ((168,115),(168,136),(184,115),(184,136)):
        w.set(x,6,z,U+'potted_evergreen',facing='south')
    for x in (138,150,173):vent(w,x,19,126,6)
    w.sign(164,9,129,'west',['会议室','BRIEFING'],wood='warped')
    w.box(165,6,129,165,10,129,TEAL)

def yard(w):
    # Silvery cistern silhouettes and decorative service shed.
    w.box(178,5,64,207,5,107,TILE)
    for xx,zz,rr,h in ((184,70,5,16),(198,70,6,23),(201,96,5,17),(185,98,4,14)):
        for y in range(6,h):
            ring(w,xx,y,zz,rr,METAL if y%4 else RIB,1.4)
        disk(w,xx,h,zz,rr+.45,RIB)
        disk(w,xx,h+1,zz,rr-1.1,METAL)
        disk(w,xx,h+2,zz,rr-2.5,WHITE)
        w.set(xx,h+3,zz,'end_rod',facing='up')
        w.box(xx-rr-1,6,zz,xx-rr-1,h,zz,'ladder',facing='west')
        for y in (7,h-2):ring(w,xx,y,zz,rr+.4,TEAL,1.3)
    w.box(174,6,62,174,10,62,BEAM)
    w.box(174,11,62,206,11,62,GRID)
    for xx in range(174,207,8):w.box(xx,6,62,xx,10,62,BEAM)
    shell(w,190,111,207,130,14,wall=PALE)
    for xx in (191,199):
        w.box(xx,6,130,xx+6,11,130,RIB)
        w.box(xx,11,130,xx+6,11,130,RUST)
        for i in range(3):w.set(xx+i*2+1,9,130,GLASS)
    w.air(192,6,130,196,10,130)
    w.box(192,5,130,196,5,142,STONE)
    for xx in (192,198,204):
        for zz in (114,118,122):
            w.box(xx,6,zz,xx+1,7,zz+1,R+'spruce_planks_crate')
            w.set(xx,8,zz,'lantern')
    for z in (113,120,127):w.box(192,13,z,205,13,z,WARM)
    for z in (69,80,93,101):
        pole(w,207,z,-1,0)
    for x,z in ((70,116),(70,135),(192,138),(203,137),(22,62),(24,26)):
        island(w,x,z,2,'oak',7)
    for x,z in ((17,38),(29,38),(43,64),(165,59)):
        if z<60:continue
        w.box(x-1,6,z-1,x+1,6,z+1,'moss_block')
        w.set(x,7,z,U+'potted_bush',facing='south')

def build(w):
    lakefront(w)
    great_hall(w);workers(w)
    installations(w);forum(w);studio(w);yard(w);parking_and_lighting(w)
    w.cut('walking spine',113,6,56,122,11,150)
    w.cut('garden path',62,6,89,72,11,141)
    # Open west ring path across the two narrow garden beds.
    for z in (114,133):w.air(66,6,z,68,7,z)
    w.air(34,6,70,40,9,70)
    w.air(34,6,139,40,9,139)
    w.air(62,6,90,62,9,96)
    for z in (80,91,102):
        w.set(66,5,z,LIGHT)


def parking_and_lighting(w):
    # Tree-lined western arrival court and staff parking.
    w.air(13,6,21,38,17,34)
    w.air(13,6,41,38,17,56)
    w.box(12,5,23,39,5,33,ROAD)
    w.box(12,5,41,39,5,54,ROAD)
    for xx in range(14,40,5):
        for z0,z1 in ((25,33),(41,49)):
            w.box(xx,5,z0,xx,5,z1,WHITE)
    def car(cx,cz,shade,d):
        for dx in (-1,0,1):
            for j in range(-3,4):
                z=cz+d*j
                w.set(cx+dx,6,z,R+'coal_block_circles' if abs(j)==2 and dx else BEAM)
                w.set(cx+dx,7,z,shade+'_concrete')
                if -2<=j<=1:
                    w.set(cx+dx,8,z,shade+'_concrete' if j==-2 else 'gray_stained_glass')
                    w.set(cx+dx,9,z,shade+'_carpet')
                elif j==3:w.set(cx+dx,7,z,WARM if dx else BEAM)
                elif j==-3 and dx:w.set(cx+dx,7,z,'red_stained_glass')
    for x,z,color,d in ((16,29,'blue',1),(21,29,'white',1),(31,29,'yellow',1),(36,29,'light_gray',-1),
                        (21,45,'red',-1),(26,45,'cyan',1),(36,45,'white',-1)):
        car(x,z,color,d)
    for x in (14,27,38):pole(w,x,52,0,-1)
    for x in range(16,40,4):
        w.set(x,5,52,U+'drain',facing='south')
    # Floor beacons are useful below the high trusses.
    for x in range(46,193,8):
        for z in (34,40):
            if w.get(x,5,z) in (STONE,TILE,'minecraft:smooth_stone','minecraft:light_gray_concrete',PAPER):
                w.set(x,5,z,LIGHT)
    for x in (89,151):
        for i in range(16):
            t=i*pi/8
            xx=x+round(13*cos(t));zz=84+round(13*sin(t))
            w.set(xx,5,zz,WARM)
    for x in range(138,184,6):
        for z in (115,132):
            if w.get(x,5,z) in (TILE,STONE):w.set(x,5,z,LIGHT)
    for x in range(77,128,6):
        for z in (116,131):
            if w.get(x,5,z)==PAPER:w.set(x,5,z,WARM)
    for xx in (177,205):
        for zz in (77,88):
            w.set(xx,5,zz,WARM)
    # Lake Anna promenade direction boards.
    for x,z,facing,lines in ((70,121,'south',['员工中心 ←','接待厅 →']), (111,97,'south',['↑ 变压器展厅','← 树庭  星环 →']),
                              (124,67,'south',['← 观景桥','机库 · 库房 →']), (130,150,'south',['NORTH ANNA','← 接待 · 树庭','监控室 →'])):
        w.box(x,6,z,x,8,z,TEAL)
        w.sign(x,7,z+1,facing,lines,wood='warped')
        w.set(x,9,z,'lantern')

