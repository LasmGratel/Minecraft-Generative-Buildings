"""Static walking check for a Minecraft structure. Requires only NumPy and stdlib.

python walkthrough.py [directory] --start X Y Z [--targets points.json] [--json]
Coordinates are x,y,z of the floor block, including the stair or slab itself.
points.json may be {"lobby":[x,y,z], "gallery":{"pos":[x,y,z],"radius":1}}.
The optional radius accepts only a same-floor Manhattan offset. The input files
(grid.npy in Y,Z,X order and palette.json) are always opened read-only.

The default graph uses reversible steps: no jumping, swimming, climbing,
breaking blocks, crouching, or walking on furniture. --jump also permits
ordinary one-block steps (not sprint gaps). Distances count cardinal moves.
Collision is approximate: centered column, straight stair edges, 29/16 block
height, openable wooden doors, open gates, thin floor coverings. Detailed
multipart shapes, custom collision meshes and dynamic redstone are not simulated.
"""
import argparse
from collections import deque
import json
from pathlib import Path
import sys

try:
    import numpy as np
except ImportError:
    # Accommodate an unpacked local NumPy in a sibling project's work/lib.
    here = Path(__file__).resolve().parent
    for lib in (here / 'lib', here.parents[2] / 'Wolfsburg-Kanalwerk' / 'work' / 'lib'):
        if (lib / 'numpy').is_dir():
            sys.path.insert(0, str(lib))
            break
    import numpy as np

# Cardinal index, opposite index by (i+2)%4. Axis mask 1=X, 2=Z, 3=both.
NAMES = ('north', 'east', 'south', 'west')
CARDINAL = ((0,-1), (1,0), (0,1), (-1,0))
AIR = (0, 16, 0, 3, -1)
OBSTACLE = (0, 0, 0, 0, -1)
FULL = (16, 0, 0, 3, -1)
HEIGHT = 29
FREE = {
    'air', 'cave_air', 'void_air', 'structure_void', 'light', 'torch', 'wall_torch',
    'lever', 'redstone_wire', 'tripwire', 'tripwire_hook', 'short_grass', 'tall_grass',
    'fern', 'large_fern', 'dead_bush', 'vine', 'ladder', 'glow_lichen', 'sugar_cane',
    'dandelion', 'poppy', 'cornflower', 'allium', 'azure_bluet', 'oxeye_daisy',
    'blue_orchid', 'lily_of_the_valley', 'sunflower', 'lilac', 'peony', 'rose_bush',
    'small_dripleaf', 'wheat', 'carrots', 'potatoes', 'beetroots', 'hanging_roots',
    'rail', 'powered_rail', 'detector_rail', 'activator_rail', 'snow_layer',
}
BLOCKED = {
    'lava','water','bubble_column','powder_snow','fire','soul_fire','magma_block',
    'pointed_dripstone','cactus','cobweb','iron_bars','chain','glass_pane','end_rod',
    'lightning_rod','lantern','soul_lantern','flower_pot','candle','cake',
    'armor_stand','brewing_stand','lectern','grindstone','anvil','bell','hopper',
    'cauldron','campfire','soul_campfire','chest','trapped_chest','ender_chest',
    'scaffolding','bamboo','lily_pad','kelp','seagrass','sweet_berry_bush',
}
# Full structural cubes in this mod. Unknown mod furniture stays conservative.
YUUSHYA_CUBES = {
    'red_bricks','black_bricks','mossy_bricks','smoke_bricks','gray_wall',
    'asphalt','asphalt_pbr','reinforced_concrete','top_reinforced_concrete',
    'smooth_marble','smooth_dark_stonetile','smooth_stonetile','smooth_sandtile',
    'marble','square_brick','gray_tile','blue_metal','drain','drainage_channel',
    'warning_sign','wore_metal','wore_stone','dark_square_bricks','park_tile',
    'stone_with_dot','tactile_paving','tactile_paving_spot','scarlet_tile',
}

def material(entry):
    """Return support height, underside, overlay thickness, opening axes, stair direction."""
    full_id, attrs = entry
    ns, _, k = full_id.rpartition(':')
    a = dict(attrs)
    facing = a.get('facing','north')
    axis = 2 if facing in ('north','south') else 1
    if ns == 'yuushya':
        if k in YUUSHYA_CUBES or k.endswith(('_worn_concrete','_acrylic','_concrete_top')) or k.startswith(('road_marking_', 'pale_bricks', 'marble_bricks')):
            return FULL
        if k.startswith('carpet_'):
            return (0,16,1,3,-1)
        if k.endswith(('_door','_door_slide')):
            return (0,16,0,axis,-1)
        return OBSTACLE
    if k.endswith(('_door','_fence_gate')):
        if k == 'iron_door' and a.get('open') != 'true':
            return OBSTACLE
        return (0,16,0,axis,-1)
    if k.endswith('_trapdoor'):
        if a.get('open') == 'true':
            return AIR
        return (16,13,0,3,-1) if a.get('half') == 'top' else (3,0,0,3,-1)
    if k.endswith(('_slab','_slab_connecting')):
        return {'top':(16,8,0,3,-1),'double':FULL}.get(a.get('type'),(8,0,0,3,-1))
    if k.endswith(('_stairs','_stairs_connecting')):
        if a.get('half') == 'top':
            return FULL
        return (16,0,0,3,NAMES.index(facing))
    if k.endswith(('_carpet','_pressure_plate')) or k in ('moss_carpet','pale_moss_carpet'):
        return (0,16,1,3,-1)
    if k == 'snow':
        layers = int(a.get('layers','1'))
        return AIR if layers <= 1 else (2*(layers-1),0,0,3,-1)
    if k in FREE or k.endswith(('_button','_torch','_sign','_banner','_tulip','_sapling')):
        return AIR
    if k in BLOCKED or k.startswith('potted_') or k.endswith(('_wall','_fence','_pane','_candle','_bed','_head','_skull','_cauldron')):
        return OBSTACLE
    if k in ('dirt_path','farmland'):
        return (15,0,0,3,-1)
    return FULL

class WalkGraph:
    def __init__(self, grid, palette, jump=False):
        if grid.ndim != 3 or grid.dtype.kind not in 'ui' or not grid.size:
            raise ValueError('grid.npy must be a nonempty integer [y,z,x] array')
        if int(grid.min()) < 0 or int(grid.max()) >= len(palette):
            raise ValueError('grid.npy contains invalid palette indices')
        self.grid, self.palette = grid, palette
        self.ny, self.nz, self.nx = grid.shape
        self.plane = self.nz*self.nx
        self.jump = jump
        self.profiles = np.asarray([material(e) for e in palette]+[AIR],dtype=np.int16)
        self.nodes = {}
        # Per-layer tables avoid allocating more 3-D arrays the size of the structure.
        sky = np.full((self.nz,self.nx),len(palette),dtype=np.int32)
        def layer(y):
            return self.grid[y] if y < self.ny else sky
        top,under,cover,axes,stair = self.profiles.T
        for y in range(self.ny):
            g = layer(y)
            supports = top[g]
            if not supports.any():
                continue
            one,two,three = layer(y+1),layer(y+2),layer(y+3)
            foot = supports + cover[one]
            # Vertical free space above the standing surface. The third block
            # matters when approaching a higher surface and when jumping.
            ceiling = np.where(under[one] < 16,16 + under[one],
                      np.where(under[two] < 16,32 + under[two],48 + under[three]))
            if self.jump:
                ceiling = np.where(ceiling==64,64 + under[layer(y+4)],ceiling)
            gates = axes[one] & axes[two]
            ok = (supports > 0) & (ceiling-foot >= HEIGHT) & (gates != 0)
            flat = np.flatnonzero(ok)
            rows = zip(foot[ok].tolist(),ceiling[ok].tolist(),gates[ok].tolist(),stair[g[ok]].tolist())
            self.nodes.update(zip((flat+y*self.plane).tolist(),rows))
        self.steps = (-self.nx,1,self.nx,-1)

    def inside(self,p):
        x,y,z = p
        return 0<=x<self.nx and 0<=y<self.ny and 0<=z<self.nz

    def index(self,p):
        x,y,z = p
        return y*self.plane+z*self.nx+x if self.inside(p) else -1

    def xyz(self,i):
        y,r=divmod(i,self.plane)
        z,x=divmod(r,self.nx)
        return (x,y,z)

    def neighbors(self,i):
        h,ceil,gate,ramp = self.nodes[i]
        x=i%self.nx
        z=(i%self.plane)//self.nx
        # Edges use the height on the shared side. A bottom stair faces uphill,
        # so its side opposite the facing direction has a lower tread.
        for direction,delta in enumerate(self.steps):
            if (direction==0 and z==0) or (direction==1 and x+1==self.nx) or (direction==2 and z+1==self.nz) or (direction==3 and x==0):
                continue
            axis = 1 if direction%2 else 2
            if not gate & axis:
                continue
            h1=h-(8 if ramp==(direction+2)%4 else 0)
            for dy in (0,1,-1):
                j=i+delta+dy*self.plane
                other=self.nodes.get(j)
                if other is None:
                    continue
                h2,ceil2,gate2,ramp2=other
                if not gate2 & axis:
                    continue
                h2 += 16*dy - (8 if ramp2==direction else 0)
                rise=abs(h2-h1)
                if rise > (16 if self.jump else 9):
                    continue
                need=max(h1,h2)+HEIGHT
                if rise>9:
                    need+=4  # extra vertical clearance near jump apex
                if min(ceil,ceil2+16*dy) >= need:
                    yield j

    def distances(self,start):
        s=self.index(start)
        if s not in self.nodes:
            return {}
        d={s:0}
        q=deque([s])
        while q:
            i=q.popleft()
            for j in self.neighbors(i):
                if j not in d:
                    d[j]=d[i]+1
                    q.append(j)
        return d

    def components(self,reached):
        sizes=[]
        unseen=set(self.nodes).difference(reached)
        while unseen:
            q=[unseen.pop()]
            size=0
            while q:
                i=q.pop()
                size+=1
                for j in self.neighbors(i):
                    if j in unseen:
                        unseen.remove(j)
                        q.append(j)
            sizes.append(size)
        return sorted(sizes, reverse=True)

    def reason(self,p):
        if not self.inside(p):
            return 'outside_grid'
        if self.index(p) in self.nodes:
            return 'disconnected'
        x,y,z=p
        floor=self.grid[y,z,x]
        if self.profiles[floor,0] <= 0:
            return 'no_walkable_support: '+self.palette[floor][0]
        for a in range(y+1,min(self.ny,y+4)):
            idx=self.grid[a,z,x]
            if self.profiles[idx,1]<16:
                return f'obstruction at ({x},{a},{z}): '+self.palette[idx][0]
        return 'insufficient_clearance'

    def report(self,start,targets,components=False):
        d=self.distances(start)
        result={'size_xyz':[self.nx,self.ny,self.nz],'mode':'jump' if self.jump else 'walk',
                'start':start,'standable':len(self.nodes),'reachable':len(d),'targets':{}}
        if not d:
            result['start_error']=self.reason(start)
        if components:
            sizes=self.components(d)
            result['component_count']=len(sizes)+int(bool(d))
            result['largest_other_components']=sizes[:10]
        rp=None
        for name,spec in targets.items():
            if isinstance(spec,dict):
                pos=spec['pos']
                radius=int(spec.get('radius',0))
            else:
                pos=spec
                radius=0
            if len(pos)!=3 or any(type(v) is not int for v in pos) or radius<0:
                raise ValueError(f'Invalid target {name}: expected integer xyz and nonnegative radius')
            i=self.index(pos)
            answer={'pos':pos,'reachable':i in d}
            if i in d:
                answer['steps']=d[i]
            else:
                answer['reason']=self.reason(pos)
                if d:
                    if rp is None:
                        rp=np.asarray([self.xyz(j) for j in d],dtype=np.int32)
                    delta=np.abs(rp-np.asarray(pos))
                    dist=delta.sum(axis=1)
                    # BFS insertion order resolves ties in favor of the shortest path.
                    same=delta[:,1]==0
                    if same.any():
                        k=int(np.argmin(np.where(same,dist,np.iinfo(np.int64).max)))
                        q=rp[k].tolist()
                        answer['nearest_same_floor']={'pos':q,'offset':int(dist[k]),'steps':d[self.index(q)]}
                        if int(dist[k])<=radius:
                            answer['reachable']=True
                            answer['steps']=d[self.index(q)]
                            answer['accepted_within_radius']=radius
                    k=int(np.argmin(dist))
                    q=rp[k].tolist()
                    answer['nearest']={'pos':q,'offset':int(dist[k]),'steps':d[self.index(q)]}
            result['targets'][name]=answer
        return result


def main():
    ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('directory',type=Path,nargs='?',default=Path.cwd())
    ap.add_argument('--start',type=int,nargs=3,metavar=('X','Y','Z'))
    ap.add_argument('--targets','--points',type=Path,help='JSON object with named [x,y,z] floor points or {pos,radius}')
    ap.add_argument('--components',action='store_true',help='count disconnected components and report the ten largest')
    ap.add_argument('--jump',action='store_true',help='permit ordinary one-block jumps with overhead room')
    ap.add_argument('--json',action='store_true',help='write JSON to standard output')
    ap.add_argument('--strict',action='store_true',help='return code 1 if a target is unreachable')
    a=ap.parse_args()
    targets=json.loads(a.targets.read_text(encoding='utf-8-sig')) if a.targets else {}
    start=a.start
    if 'targets' in targets and isinstance(targets['targets'],dict) and 'pos' not in targets['targets']:
        start=start or targets.get('start')
        targets=targets['targets']
    if start is None:
        ap.error('supply --start X Y Z or a targets file with start and targets')
    g=WalkGraph(np.load(a.directory/'grid.npy',mmap_mode='r',allow_pickle=False),
                json.loads((a.directory/'palette.json').read_text(encoding='utf-8-sig')),a.jump)
    r=g.report(start,targets,a.components)
    if a.json:
        print(json.dumps(r,indent=2,ensure_ascii=True))
    else:
        print(f"{r['mode']} from {start} | {r['reachable']:,}/{r['standable']:,} walkable positions reached")
        if 'start_error' in r:
            print('Invalid start:',r['start_error'])
        if a.components:
            print(f"{r['component_count']} components | largest other sizes {r['largest_other_components']}")
        for name,t in r['targets'].items():
            if t['reachable'] and 'reason' not in t:
                print(f"OK {name} {t['pos']}: {t['steps']} steps")
            else:
                tag='NEAR' if t['reachable'] else 'BLOCKED'
                print(f"{tag} {name} {t['pos']}: {t['reason']}")
                for k in ('nearest','nearest_same_floor'):
                    if k in t and (k=='nearest' or t[k]!=t['nearest']):
                        v=t[k]
                        print(f"  {k} {v['pos']}, offset {v['offset']}, {v['steps']} steps")
    if 'start_error' in r or (a.strict and any(not i['reachable'] for i in r['targets'].values())):
        return 1
    return 0

if __name__=='__main__':
    raise SystemExit(main())

