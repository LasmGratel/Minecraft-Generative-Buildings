
"""Contact sheet of cutaways through the generated structure itself."""
from render import frame, here
from PIL import Image,ImageDraw,ImageFont,ImageOps
def typeface(size,b=False):
    return ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if b else '')+'.ttc',size)
panels=[
    ('星环穹顶','悬挂灯环与中央光球', (134,5,67,168,37,101),15,26,77,(17,15,17)),
    ('维护工坊','维修工作台与储物区', (13,5,71,61,9,96),-22,42,62,(24,2,12)),
    ('监控室','三排坐席与六联屏幕', (134,5,112,164,14,135),17,30,46,(15,4,11)),
    ('变压器展厅','铜环雕塑与观景桥', (44,5,20,106,27,53),-16,29,80,(31,8,16)),
    ('员工餐厅','湖景餐位与中庭步道', (13,12,107,61,16,138),-17,43,65,(24,2,15)),
    ('员工宿舍','独立房间与共用盥洗区', (13,19,71,61,22,97),20,45,62,(24,1,12)),
]
canvas=Image.new('RGB',(2010,2150),'#F3F6F6')
draw=ImageDraw.Draw(canvas)
draw.text((60,35),'NORTH ANNA    /    室内剖视',font=typeface(48,True),fill='#143B3B')
draw.text((1950,60),'MINECRAFT   1.21.1',anchor='ra',font=typeface(26,True),fill='#427677')
draw.line((60,122,1950,122),fill='#95B6B6',width=2)
for i,(name,sub,crop,a,e,span,center) in enumerate(panels):
    x=60+(i%2)*965;y=152+(i//2)*638
    im=frame(here/'work',here/'work'/f'cut{i}.png',a,e,(922,540),crop,span,center)
    canvas.paste(im,(x,y))
    draw.text((x,y+553),f'{i+1:02d}    '+name,font=typeface(28,True),fill='#153B3B')
    draw.text((x+920,y+558),sub,font=typeface(23),anchor='ra',fill='#4B6F70')
draw.line((60,2065,1950,2065),fill='#95B6B6',width=2)
draw.text((60,2085),'按结构方块数据绘制。家具与玻璃采用简化模型，游戏内效果取决于材质包。',font=typeface(22),fill='#406365')
canvas.save(here.parent/'north_anna_interiors.png')
canvas.thumbnail((1100,980));canvas.save(here/'work'/'cuts.jpg',quality=94)

