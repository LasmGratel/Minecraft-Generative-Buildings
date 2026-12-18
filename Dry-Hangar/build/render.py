
"""Offline voxel-study renderer. The guide uses icon-sampled colours, not game screenshots."""
import sys,json
from pathlib import Path
from math import sin,cos,radians
from PIL import Image,ImageFilter,ImageChops,ImageEnhance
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
    if 'gift_box_' in s:return D.get('minecraft:'+s.split('gift_box_')[1],{'top':(200,75,68)})['top']
    if s in ('gray_stained_glass','black_stained_glass'):return (55,87,115) if s[0]=='g' else (37,55,74)
    if s=='light_blue_stained_glass':return (119,182,216)
    if s=='a_light_gray_vertical_compact':return (166,174,180)
    if s=='a_metal_blindwall_0':return (188,197,207)
    if s=='grille_1':return (138,151,161)
    if s=='iron_bars':return (56,73,88)
    if s.startswith('steel_structure'):return (77,85,96)
    if s.endswith(('pole_red_concrete','stairs_red_concrete')):return (190,48,39)
    if s in ('handrail_middle_yellow_concrete','fence_yellow_concrete'):return (234,176,50)
    if s in ('drain','drainage_channel'):return (68,76,82)
    if s=='spruce_leaves':return (44,91,78)
    if s in ('snow','snow_block'):return (230,243,252)
    if s in ('fluorescent_lamp','incandescent_lamp'):return (251,238,198)
    if s=='polished_basalt':return (69,77,85)
    if s in ('post_gray_concrete','horizontal_post_gray_concrete'):return (64,74,78)
    if s=='white_windows_door':return (224,229,232)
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
uniform sampler3D vox;
uniform bool night;
uniform vec3 dims;
uniform bool interior;
out vec4 pixel;
float h(vec2 q){return fract(sin(dot(q,vec2(76.19,10.477)))*3467.3);}
void main(){
    if(lit==-5.){
        float edge=min(min(uv.x,1.-uv.x),min(uv.y,1.-uv.y));
        if(edge>.14 && abs(uv.x-uv.y)>.10 && abs(uv.x+uv.y-1.)>.10)discard;
    }
    if(lit==-6. && !shadows)discard;
    if(lit==-8. && uv.y>.07 && uv.y<.91 && abs(uv.y-.50)>.046 && uv.x>.07 && uv.x<.93)discard;
    float shade=1.;
    if(shadows){
      vec4 t=light*vec4(p+normal*.08,1.);
      vec3 q=t.xyz*.5+.5;
      float visible=0.;
      for(int u=-1;u<=1;u++)for(int v=-1;v<=1;v++)visible+=texture(sm,vec3(q.xy+vec2(u,v)/6144.,q.z-.00003));
      shade=(visible/9.);
    }
    float L=max(dot(sun,normal),0.);
    float d=min(min(uv.x,1.-uv.x),min(uv.y,1.-uv.y));
    float rim=.86+.14*smoothstep(.0,.037,d);
    vec3 k=vec3(.61,.68,.76)+vec3(.545,.483,.386)*L*shade+vec3(.09)*normal.y;
    vec3 samplePos=(p+normal*.62+vec3(.5))/dims;
    float ao=textureLod(vox,samplePos,.20).r*.50+
             textureLod(vox,(p+normal*1.48+vec3(.5))/dims,1.6).r*.40+
             textureLod(vox,(p+normal*3.1+vec3(.5))/dims,2.8).r*.38;
    vec2 local=textureLod(vox,samplePos,1.2).gb*1.3+
          textureLod(vox,samplePos,2.6).gb*4.4+textureLod(vox,samplePos,3.9).gb*10.;
    vec3 illumination=min(.52,local.x)*vec3(.88,1.,1.09)+min(.69,local.y)*vec3(1.,.68,.32);
    if(interior)k+=vec3(.083,.074,.067)+.048*normal.y;
    if(night)k=vec3(.15,.225,.36)+.13*L*shade+.05*normal.y;
    k=(k+illumination)*(1.-min(.6,ao));
    vec3 rgb=col*k*rim;
    float noise=h(floor(p.xz*8.)+floor(p.y*8.)*2.17);
    rgb*=.971+.058*noise;
    if(lit==-2. && abs(normal.y)<.5)rgb*=.83+.17*smoothstep(.04,.21,abs(fract(uv.x*2.)-.5));
    if(lit==-3. && abs(normal.y)<.5)rgb*=.74+.26*smoothstep(.04,.26,abs(fract(uv.y*2.)-.5));
    if(lit==-4. && normal.y>.5)rgb*=.4+.6*step(.32,fract(uv.x*4.));
    if(lit==-6.){
        float refl=.05+.038*sin(p.y*.52+p.z*.2+p.x*.11);
        rgb=(rgb+refl)*(d<.043?.63:1.);
        if(interior && !night && p.y>19.)rgb=mix(rgb,vec3(.58,.77,.90),.45);
    }
    if(lit==-7. && uv.x>.40 && uv.x<.6 && ((uv.y<.36 && fract(p.y)>.48)|| (uv.y>.55 && fract(p.y)<.51)))rgb*=.3;
    if(lit>.5)rgb=col*(.9+.10*max(normal.y,.0)+.04*noise);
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
        ax=2 if p.get('facing') in ('north','south') else 0
        val=1 if p.get('facing') in ('east','south') else -1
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
        if s=='snow':scales[j,1]=int(p.get('layers',1))/8;off[j,1]=(scales[j,1]-1)/2
        if s=='chain':scales[j]=(.15,.15,.15);scales[j,'xyz'.index(p.get('axis','y'))]=1
        if s in ('end_rod','lightning_rod'):
            scales[j]=(.22,.22,.22);scales[j,1 if p.get('facing') in ('up','down') else ax]=1
        if s.endswith(('_button','_sign')) or s in ('ladder','lever','grille_1','ventilator'):
            scales[j]=(1,1,1)
            if s.endswith('_button') or s=='lever':scales[j]=(.4,.35,.4)
            if s.endswith('_sign'):scales[j]=(.94,.54,.94)
            scales[j,ax]=.13;off[j,ax]=-.42*val
        if s.endswith('_door'):scales[j,ax]=.2;off[j,ax]=-.36*val;light[j]=-7
        if s.endswith('trapdoor'):
            if p.get('open')=='true':
                scales[j]=1;off[j]=0;scales[j,ax]=.17;off[j,ax]=-.41*val
            elif p.get('half')=='top':off[j,1]=.44
        if s.startswith(('fence_','handrail_middle_')):scales[j,ax]=.14;light[j]=-8
        if s.endswith('_wall') and n.startswith('minecraft:'):scales[j]=(.52,1,.52)
        if s.startswith(('post_','pole_','pipe_vertical','pipe_horizontal','horizontal_pole','horizontal_post')):
            scales[j]=.33;scales[j,2-ax if 'horizontal' in s else 1]=1
        if s in ('fluorescent_lamp','incandescent_lamp'):scales[j]=(.85,.24,.85);off[j,1]=.36;light[j]=1
        if s=='a_light_gray_vertical_compact' or s=='grille_1':light[j]=-2
        if s.startswith('a_metal_blindwall_'):light[j]=-3
        if s.startswith('drain'):light[j]=-4
        if s.startswith('steel_structure'):light[j]=-5
        if s.endswith('_stained_glass'):light[j]=-6
        if s.endswith(('mug','bottle','paper_cup','telephone_0','books','call_bell')):scales[j]=(.42,.41,.42);off[j,1]=-.295
        if 'gift_box' in s:scales[j]=.62 if 'small' in s else .85;off[j,1]=(scales[j,1]-1)/2
        if s.startswith(('monitor_','laptop','desk_lamp')):scales[j]=(.75,.55,.75);off[j,1]=-.225
        if 'chair_' in s:scales[j]=(.74,.9,.74);off[j,1]=-.05
    ok=arr!=0
    opaque=ok & (np.prod(scales,axis=1)[arr]>.96) & (light[arr]!=-5)
    core=opaque.copy()
    for axis in range(3):
        for sign in (-1,1):core&=np.roll(opaque,sign,axis=axis)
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
    lum=(light[arr]>0)
    warm=lum&(colors[arr,0]>colors[arr,2])
    field=np.stack((opaque,lum&~warm,warm),axis=-1).astype('f2')
    vol=c.texture3d((arr.shape[2],arr.shape[0],arr.shape[1]),3,field.transpose(1,0,2,3).tobytes(),dtype='f2')
    vol.repeat_x=vol.repeat_y=vol.repeat_z=False
    vol.build_mipmaps()
    return vbo,vao,len(pid),vol

def frame(root,out,angle=0,el=0,size=(2250,1380),crop=None,span=None,center=None,eye=None,fov=63,night=False,interior=False):
    p=json.loads((root/'palette.json').read_text())
    g=np.load(root/'grid.npy')
    if crop:
        x,y,z,X,Y,Z=crop
        g=g[y:Y+1,z:Z+1,x:X+1].copy()
    vbo,vao,count,vol=mesh(g,p)
    h,d,w=g.shape
    a=radians(angle);e=radians(el)
    target=np.array(center if center is not None else [(w-1)*.5,h*.23,(d-1)*.5])
    view=norm(np.array([sin(a)*cos(e),sin(e),cos(a)*cos(e)]))
    sun=norm(np.array([-.58,.86,.65]))
    span=span or (w*abs(cos(a))+d*abs(sin(a)))*1.06
    W,H=size[0]*2,size[1]*2
    cam=proj(span,span*H/W)@camera(target+view*400,target)
    if eye is not None:
        f=1/np.tan(np.deg2rad(fov)/2)
        perspective=np.array([[f*H/W,0,0,0],[0,f,0,0],[0,0,-1.0002,-.20],[0,0,-1,0]])
        cam=perspective@camera(np.array(eye),target)
    middle=np.array([w/2,h/2,d/2])
    sunvp=proj(max(w,d)*1.55,max(w,d)*1.55)@camera(middle+sun*400,middle)
    depth=c.depth_texture((6144,6144))
    depth.compare_func='<=';depth.repeat_x=depth.repeat_y=False
    shadow=c.framebuffer(depth_attachment=depth)
    shadow.use();shadow.clear(depth=1)
    prog['sun'].value=tuple(sun);prog['sm'].value=0;prog['shadows'].value=False
    prog['night'].value=night;prog['interior'].value=interior
    prog['dims'].value=(w,h,d);prog['vox'].value=1;vol.use(1)
    prog['light'].write(matrix(sunvp));prog['vp'].write(matrix(sunvp))
    c.enable(mg.DEPTH_TEST|mg.CULL_FACE)
    vao.render(mode=mg.TRIANGLES,vertices=36,instances=count)
    fb=c.simple_framebuffer((W,H),components=4)
    bg=(.065,.125,.23) if night else (.64,.79,.90) if eye is not None else (.88,.91,.93)
    fb.use();fb.clear(*bg,1,depth=1)
    depth.use(0)
    prog['shadows'].value=True;prog['vp'].write(matrix(cam))
    vao.render(mode=mg.TRIANGLES,vertices=36,instances=count)
    im=Image.frombytes('RGB',(W,H),fb.read(components=3)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    if eye is not None:
        pixels=np.asarray(im).copy()
        mask=np.max(abs(pixels.astype('i2')-np.round(np.array(bg)*255)),axis=2)<1.1
        top,bottom=((14,23,47),(48,80,122)) if night else ((91,146,199),(218,234,241))
        grad=np.linspace(top,bottom,H)[:,None,:]
        pixels=np.where(mask[:,:,None],grad,pixels).astype('uint8')
        im=Image.fromarray(pixels)
    im=im.resize(size,Image.Resampling.LANCZOS)
    if night or interior:
        pix=np.asarray(im).astype('f4')/255.
        br=(pix[:,:,0]*.35+pix[:,:,1]*.53+pix[:,:,2]*.12)
        halo=Image.fromarray(np.clip(pix*np.clip((br-.78)*5,0,1)[:,:,None]*255,0,255).astype('uint8'))
        for scale,strength in ((.002,.21),(.009,.27),(.031,.19)):
            blur=np.asarray(halo.filter(ImageFilter.GaussianBlur(scale*size[0]))).astype('f4')/255.
            pix+=np.sqrt(blur)*strength*(1.-pix)
        im=Image.fromarray(np.clip(pix*255,0,255).astype('uint8'))
    im=ImageEnhance.Contrast(im).enhance(1.055)
    im.save(out,quality=96,subsampling=0)
    for obj in (vao,vbo,fb,shadow,depth,vol):obj.release()
    print(out,flush=True)
    return im


