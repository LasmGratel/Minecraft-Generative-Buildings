"""Render perspective or cutaway previews directly from the exported design."""
from render import frame,here,sys
root=here/'work'
out=here.parent/'预览'
out.mkdir(exist_ok=True)
scenes={
'01-外观':dict(eye=(71,7.5,207),center=(82,19.2,152),fov=62),
'02-库内':dict(eye=(82,12.1,52),center=(82,13.2,122),fov=54,interior=True),
'03-东侧维修区':dict(eye=(63,11,84),center=(117,14,94),fov=52,interior=True),
'04-西侧夹层':dict(eye=(91,11,120),center=(48,12,103),fov=51,interior=True),
'05-剖视':dict(angle=-26,el=51,crop=(27,3,27,137,20,154),span=189,center=(55,9,63)),
'06-鸟瞰':dict(angle=33,el=32,span=290,center=(88,13,104)),
'07-夜景':dict(eye=(90,7,208),center=(82,19.8,152),fov=60,night=True),
'08-屋架':dict(eye=(65,18,45),center=(83,29,97),fov=62,interior=True),
'09-前场':dict(angle=-6,el=11,span=180,center=(84,20,118)),
'10-工位':dict(eye=(106,7.5,68),center=(121,7.8,79),fov=58,interior=True),
}
if __name__=='__main__':
    opts=sys.argv[1:]
    draft='-d' in opts
    for name,params in scenes.items():
        if any(s.isnumeric() for s in opts) and str(int(name[:2])) not in opts:continue
        size=(1200,675) if draft else (2400,1350)
        if name[:2]=='05':size=(1200,960) if draft else (2400,1920)
        if name[:2]=='06':size=(1200,856) if draft else (2400,1712)
        frame(root,(root/(name[:2]+'.jpg') if draft else out/(name+'.jpg')),size=size,**params)
