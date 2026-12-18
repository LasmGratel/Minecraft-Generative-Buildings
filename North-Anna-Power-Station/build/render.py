
"""Offline voxel-study renderer. The guide uses icon-sampled colours, not game screenshots."""
import sys,json
from pathlib import Path
from math import sin,cos,radians
from PIL import Image,ImageDraw,ImageFont,ImageEnhance
here=Path(__file__).resolve().parent
vw=here.parents[1]/'Wolfsburg-Kanalwerk'
sys.path.insert(0,str(vw/'work'/'lib'))
import numpy as np
import moderngl as mg
D=json.loads((vw/'work'/'materials'/'icon_rgb.json').read_text())
def norm(a):return a/np.linalg.norm(a)
def camera(eye,target,up=(0,1,0)):
    d=norm(np.array(eye)-target);r=norm(np.cross(up,d));u=norm(np.cross(d,r))
    a=np.eye(4);a[:3,:3]=[r,u,d];a[:3,3]=-a[:3,:3]@eye
    return a
def proj(w,h,near=.1,far=1000):
    return np.array([[2/w,0,0,0],[0,2/h,0,0],[0,0,-2/(far-near),-(far+near)/(far-near)],[0,0,0,1]])
def matrix(m):return m.astype('f4').T.tobytes()
def color(b):
    s=b.split(':')[-1]
    if s in ('air','light','structure_void'):return (0,0,0)
    if 'stained_glass' in s or s=='glass':
        return (88,137,157) if s.startswith(('gray','black','cyan')) else (149,194,208) if s.startswith(('light','white')) else (66,133,168)
    if s=='water':return (45,111,148)
    if s=='grass_block':return (120,160,78)
    if s.endswith('leaves'):return (105,143,61) if 'birch' in s else (77,128,67) if 'spruce' not in s else (56,106,77)
    if s.endswith('log'):return (120,94,71) if 'birch' not in s else (211,200,184)
    if s in ('iron_bars','chain'):return (94,108,115)
    if s in ('lantern','ochre_froglight','end_rod'):return (255,235,169)
    if s in ('sea_lantern','pearlescent_froglight'):return (212,251,255)
    if s in ('azalea','flowering_azalea','short_grass','fern'):return (100,140,66)
    if s.startswith('potted_'):return (70,150,84)
    if 'office_chair' in s:return (52,61,66)
    if 'monitor' in s:return (44,56,70)
    if 'cushion_armchair_' in s or s.startswith('chair_'):
        co=s.split('chair_')[-1].replace('_wool','').replace('_concrete','')
        return D.get('minecraft:'+co+'_concrete',{'top':(129,112,85)})['top']
    if b not in D and ':' in b:
        q=b.replace('_wall_sign','_sign')
        if q in D:return D[q]['top']
    c=D.get(b,{'top':(135,126,110)})['top']
    return c if sum(c)>35 else (40,45,49)
c=mg.create_standalone_context()
vertex="""
#version 330
in vec3 offset;
in vec3 tint;
in vec3 size;
in float glow;
out vec3 col;out vec3 p;out vec3 normal;out vec2 uv;out float lit;
uniform mat4 vp;
const vec3 N[6]=vec3[6](vec3(1,0,0),vec3(-1,0,0),vec3(0,1,0),vec3(0,-1,0),vec3(0,0,1),vec3(0,0,-1));
const vec3 R[6]=vec3[6](vec3(0,0,-1),vec3(0,0,1),vec3(1,0,0),vec3(1,0,0),vec3(1,0,0),vec3(-1,0,0));
const vec3 U[6]=vec3[6](vec3(0,1,0),vec3(0,1,0),vec3(0,0,-1),vec3(0,0,1),vec3(0,1,0),vec3(0,1,0));
const vec2 C[6]=vec2[6](vec2(0,0),vec2(1,0),vec2(1,1),vec2(0,0),vec2(1,1),vec2(0,1));
void main(){
    int f=gl_VertexID/6;
    uv=C[gl_VertexID%6]; normal=N[f];lit=glow;
    vec3 q=normal*.5+R[f]*(uv.x-.5)+U[f]*(uv.y-.5);
    p=offset+size*q;
    gl_Position=vp*vec4(p,1.0);col=tint;
}
"""
fragment="""
#version 330
in vec3 p;in vec3 normal;in vec3 col;in vec2 uv;in float lit;
uniform sampler2DShadow sm;uniform mat4 light;
uniform vec3 sun;uniform bool shadows;
out vec4 pixel;
float h(vec2 q){return fract(sin(dot(q,vec2(76.19,10.477)))*3467.3);}
void main(){
    float shade=1.;
    if(shadows){
      vec4 t=light*vec4(p+normal*.08,1.);
      vec3 q=t.xyz*.5+.5;
      float visible=0.;
      for(int u=-1;u<=1;u++)for(int v=-1;v<=1;v++)visible+=texture(sm,vec3(q.xy+vec2(u,v)/4096.,q.z-.00003));
      shade=(visible/9.);
    }
    float L=max(dot(sun,normal),0.);
    float d=min(min(uv.x,1.-uv.x),min(uv.y,1.-uv.y));
    float rim=.90+.1*smoothstep(.0,.042,d);
    vec3 k=vec3(.702,.747,.803)+vec3(.445,.393,.318)*L*shade+vec3(.08)*normal.y;
    vec3 rgb=col*k*rim;
    float noise=h(floor(p.xz*8.)+floor(p.y*8.)*2.17);
    if(lit<-.5){
        rgb=col*(.87+.12*shade+.055*sin(p.x*.7+p.z*2.5)+.12*noise);
    }else{
        rgb*=.975+.05*noise;
    }
    if(lit>.5)rgb=col*1.08;
    pixel=vec4(rgb,1.);
}
"""
prog=c.program(vertex_shader=vertex,fragment_shader=fragment)
def mesh(arr,palette):
    colors=np.array([color(n) for n,v in palette],'f4')/255.
    ids=np.arange(len(palette))
    scales=np.ones((len(ids),3),'f4');light=np.zeros(len(ids),'f4');off=np.zeros((len(ids),3),'f4')
    for j,(n,v) in enumerate(palette):
        s=n.split(':')[-1];p=dict(v)
        if s in ('light','structure_void'):arr[arr==j]=0
        if s.endswith(('froglight','lantern','end_rod','torch')):light[j]=1
        if s=='water':light[j]=-1
        if s.endswith('_slab'):
            scales[j,1]=.5;off[j,1]=.25 if p.get('type')=='top' else -.25
        if s=='iron_bars' or s.endswith('_pane'):
            scales[j,0]=1 if p.get('east')=='true' or p.get('west')=='true' else .17
            scales[j,2]=1 if p.get('north')=='true' or p.get('south')=='true' else .17
        if s.endswith(('torch','chain','end_rod')):scales[j]=(.21,1,.21)
        if s.endswith(('_carpet','plate','trapdoor')):scales[j,1]=.12;off[j,1]=-.44
        if s.endswith('_sign'):scales[j]=(.9,.53,.15)
        if s.startswith('potted') or s in ('lantern','short_grass','flowering_azalea','azalea','fern','cornflower','dandelion'):scales[j]=(.6,.72,.6);off[j,1]=-.14
        if s.endswith('_bed'):scales[j,1]=.57;off[j,1]=-.215
    ok=arr!=0
    core=ok.copy()
    for axis in range(3):
        for sign in (-1,1):core&=np.roll(ok,sign,axis=axis)
    for i in range(3):
        sl=[slice(None)]*3
        for n in (0,-1):
            sl[i]=n;core[tuple(sl)]=False
    y,z,x=np.where(ok&~core)
    pid=arr[y,z,x]
    loc=np.stack((x,y,z),axis=1).astype('f4')+off[pid]
    rgba=colors[pid]*np.random.default_rng(6).uniform(.965,1.035,len(pid))[:,None]
    data=np.column_stack((loc,rgba,scales[pid],light[pid])).astype('f4')
    vbo=c.buffer(data.tobytes())
    vao=c.vertex_array(prog,[(vbo,'3f 3f 3f 1f /i','offset','tint','size','glow')])
    return vbo,vao,len(pid)

def frame(root,out,angle,el,size=(2250,1380),crop=None,span=None,center=None):
    p=json.loads((root/'palette.json').read_text())
    g=np.load(root/'grid.npy')
    if crop:
        x,y,z,X,Y,Z=crop
        g=g[y:Y+1,z:Z+1,x:X+1].copy()
        if x==134 and z==67:
            names=np.array([n for n,v in p])
            g[np.isin(names[g],['yuushya:sandstone_acrylic','yuushya:wore_metal','yuushya:square_brick'])]=0
            g[7:14,32:,:]=0
    vbo,vao,count=mesh(g,p)
    h,d,w=g.shape
    a=radians(angle);e=radians(el)
    target=np.array(center if center is not None else [(w-1)*.5,h*.23,(d-1)*.5])
    view=norm(np.array([sin(a)*cos(e),sin(e),cos(a)*cos(e)]))
    sun=norm(np.array([-.53,.86,.48]))
    span=span or (w*abs(cos(a))+d*abs(sin(a)))*1.06
    W,H=size[0]*2,size[1]*2
    cam=proj(span,span*H/W)@camera(target+view*400,target)
    sunvp=proj(max(w,d)*1.55,max(w,d)*1.55)@camera(target+sun*400,target)
    depth=c.depth_texture((4096,4096))
    depth.compare_func='<=';depth.repeat_x=depth.repeat_y=False
    shadow=c.framebuffer(depth_attachment=depth)
    shadow.use();shadow.clear(depth=1)
    prog['sun'].value=tuple(sun);prog['sm'].value=0;prog['shadows'].value=False
    prog['light'].write(matrix(sunvp));prog['vp'].write(matrix(sunvp))
    c.enable(mg.DEPTH_TEST|mg.CULL_FACE)
    vao.render(mode=mg.TRIANGLES,vertices=36,instances=count)
    fb=c.simple_framebuffer((W,H),components=4)
    fb.use();fb.clear(.885,.915,.916,1,depth=1)
    depth.use(0)
    prog['shadows'].value=True;prog['vp'].write(matrix(cam))
    vao.render(mode=mg.TRIANGLES,vertices=36,instances=count)
    im=Image.frombytes('RGB',(W,H),fb.read(components=3)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    im=im.resize(size,Image.Resampling.LANCZOS)
    im=ImageEnhance.Contrast(im).enhance(1.055)
    im.save(out,quality=96,subsampling=0)
    for obj in (vao,vbo,fb,shadow,depth):obj.release()
    print(out,flush=True)
    return im

if __name__=='__main__':
    frame(here/'work',here.parent/'north_anna_preview.png',20,24,(2160,1200),span=287,center=(111,11,95))
    frame(vw/'work',vw/'wolfsburg_preview.png',-21,26,(2160,1260),span=285,center=(108,14,90))
    for path in (here.parent/'north_anna_preview.png',vw/'wolfsburg_preview.png'):
        im=Image.open(path);im.thumbnail((1150,730));im.save(here/'work'/(path.stem+'.jpg'),quality=92)

