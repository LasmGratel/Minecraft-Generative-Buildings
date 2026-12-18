"""Snowbanks and conifers beside the hangar. The apron surface is at y=4."""
from math import sin, cos, tau, hypot
from random import Random


def _edge(x, z):
    """Distance from the apron or the outline of the template."""
    return max(0, min(x+1, 20-x, z+1, 154-z),
               min(x-146, 177-x, z+1, 151-z),
               min(x+1, 47-x, z+1, 17-z),
               min(x-119, 177-x, z+1, 17-z))


def _terrain(w, rng):
    # Broad, wind-rounded ridges and outcrops. Heights use eighths of a block
    # to avoid a staircase along the edge of the apron.
    ridges = [(9, 17, 12, 25, 2.2), (5, 62, 13, 31, 3.8),
              (13, 90, 7, 15, 1.4), (8, 119, 13, 24, 2.7),
              (34, 8, 16, 9, 1.5), (137, 6, 20, 10, 2.4),
              (164, 26, 15, 28, 2.7), (158, 63, 13, 17, 1.7),
              (170, 80, 18, 32, 4.3), (163, 115, 16, 27, 4.1),
              (170, 133, 10, 16, 2.1), (152, 128, 6, 12, 1.4)]
    rocks = [(11, 50, 3, 6), (14, 117, 3, 4), (5, 125, 4, 3),
             (27, 9, 4, 2), (155, 36, 3, 4), (162, 76, 4, 7),
             (157, 113, 5, 5), (164, 120, 5, 3), (169, 136, 3, 3)]
    surface = {}
    for z in range(154):
        for x in range(177):
            edge = _edge(x, z)
            if not edge:
                continue
            wave = 0.43 + 0.24*sin(x*.39+z*.1) + 0.21*cos(z*.39-x*.22)
            wave += 0.09*sin(x*1.1+z*.65) + rng.uniform(-.06, .06)
            hill = sum(h*max(0, 1-((x-a)/sx)**2-((z-b)/sz)**2)**1.7
                       for a,b,sx,sz,h in ridges)
            outcrop = max(1-((x-a)/sx)**2-((z-b)/sz)**2 for a,b,sx,sz in rocks)
            relief = max(0, wave + hill) * min(1, (edge-.6)/4)
            rock = outcrop + .13*sin(x*.96-z*.78) > 0
            if rock:
                relief += max(0, outcrop)*1.8 + rng.uniform(.05, .38)
            full, layers = divmod(round(relief*8), 8)
            y = 4 + full
            surface[x,z] = y
            if full > 1:
                w.box(x, 5, z, x, y-1, z, 'stone' if rock else 'dirt')
            if full:
                mat = rng.choice(('tuff','stone','andesite','andesite')) if rock else 'snow_block'
                w.set(x, y, z, mat)
            if layers and (not rock or rng.random() < .66):
                w.set(x, y+1, z, 'snow', layers=layers)
    return surface


def _stand(rng):
    # Deliberate breaks give a view through the trees from both long walls.
    # Leave the forecourt open and put the tallest trees farther up-slope.
    sites = [(8,123,20), (15,104,14), (6,73,19), (9,36,16),
             (30,8,16), (132,7,15), (161,123,19), (169,110,21),
             (155,94,17), (168,75,20), (158,41,17), (164,15,18)]
    for lo,hi,back,front,count in ((4,15,5,134,16), (151,172,6,135,24),
                                    (20,42,4,12,3), (124,146,4,12,3)):
        for _ in range(250):
            if not count:
                break
            x, z = rng.randint(lo,hi), rng.randint(back,front)
            height = rng.randint(10,19)
            if min(hypot(x-a,z-b) - (height+h)*.23 for a,b,h in sites) < .35:
                continue
            sites.append((x,z,height))
            count -= 1
    for _ in range(95):
        x, z = rng.choice((rng.randint(2,17),rng.randint(149,174))), rng.randint(3,141)
        if min(hypot(x-a,z-b) - .18*h for a,b,h in sites) > 2.3:
            sites.append((x,z,rng.randint(4,9)))
    return sites


def _pine(w, rng, surface, x, z, height, canopy):
    floor = surface[x,z]
    top = floor + height
    mature = height >= 15
    # Some pines carry a high, open crown. The firs keep their lower boughs.
    open_crown = mature and rng.random() < .37
    skirt = floor + (round(height * rng.uniform(.38,.51)) if open_crown
                     else max(2, round(height*rng.uniform(.18,.29))))
    radius = min(_edge(x,z)-1, max(1.4,height*rng.uniform(.19,.24)))
    w.box(x,floor+1,z,x,top-1,z,'spruce_log',axis='y')

    def needles(a,y,b):
        if (a,b) in surface and y>surface[a,b] and w.get(a,y,b) in ('minecraft:air','minecraft:snow'):
            w.set(a,y,b,'spruce_leaves',persistent=True,distance=1)
            canopy[a,b] = max(canopy.get((a,b),0),y)

    # Whorls have a different rotation every tier. Join successive cells
    # face to face, including the drooping ends of the lower branches.
    phase = rng.random()*tau
    tier = skirt
    while tier < top:
        frac = (top-tier)/(top-skirt)
        length = radius * frac**(.50 if open_crown else .72)
        count = max(4,round(length*1.75))
        for k in range(count):
            angle = phase + (k+rng.uniform(-.17,.17))*tau/count
            reach = max(1,round(length*rng.uniform(.78,1.1)))
            px,pz = x,z
            for j in range(1,reach+1):
                a,b = x+round(cos(angle)*j), z+round(sin(angle)*j)
                if a != px and b != pz:
                    needles(a,tier,pz)
                needles(a,tier,b)
                if reach >= 3 and j == 1 and rng.random() < .75:
                    w.set(a,tier,b,'spruce_log',axis='x' if a!=x else 'z')
                if j < reach and rng.random() < .78:
                    needles(a,tier+1,b)
                if j >= 2 and rng.random() < .56:
                    needles(a,tier-1,b)
                px,pz = a,b
        phase += 2.4
        tier += 3 if mature and tier < top-5 and rng.random() < .53 else 2
    needles(x,top,z)
    needles(x,top+1,z)


def build(w):
    rng = Random(9124016)
    surface = _terrain(w,rng)
    sites = _stand(rng)
    canopy = {}
    for x,z,height in sites:
        _pine(w,rng,surface,x,z,height,canopy)
    # Low juniper clumps along the snow line. Each clump has a rooted centre.
    for _ in range(53):
        x,z = rng.choice((rng.randint(2,17),rng.randint(149,174))),rng.randint(4,146)
        if min(hypot(x-a,z-b) for a,b,h in sites) < 3:
            continue
        y = surface[x,z]+1
        if w.get(x,y,z) not in ('minecraft:air','minecraft:snow'):
            continue
        for dx,dz in ((0,0),(1,0),(-1,0),(0,1),(0,-1)):
            a,b = x+dx,z+dz
            if dx or dz:
                if rng.random()<.37 or surface[a,b] >= y:
                    continue
            if w.get(a,y,b) in ('minecraft:air','minecraft:snow'):
                w.set(a,y,b,'spruce_leaves',persistent=True,distance=1)
                canopy[a,b] = max(canopy.get((a,b),0),y)
    # Only exposed surfaces collect snow, after all branches have grown.
    for (x,z),y in canopy.items():
        if (w.get(x,y,z)=='minecraft:spruce_leaves' and w.get(x,y+1,z)=='minecraft:air'
                and rng.random()<.74):
            w.set(x,y+1,z,'snow',layers=rng.choice((1,1,2,2,3)))
