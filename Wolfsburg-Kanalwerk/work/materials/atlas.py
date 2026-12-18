from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageStat
import textwrap, collections
root=Path('icon-exports-x32')
out=Path('Wolfsburg-Kanalwerk/work/materials')
mods = {'y':'yuushya','r':'rechiseled','m':'minecraft'}
def show(name,ls,ncol=7):
 labels=[]
 for part in ls.split():
  if part in mods: m=mods[part]
  else:
   p=root / (m+'__'+part+'.png')
   if not p.exists(): print('MISSING', p)
   else: labels.append((m,part,p))
 width,height=182,136
 bg='#18202d'
 im=Image.new('RGB',(ncol*width+20,height*((len(labels)+ncol-1)//ncol)+64),bg)
 d=ImageDraw.Draw(im)
 code=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',14)
 h=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',24)
 d.text((16,14),name.title(),font=h,fill='#eeeeee')
 for i,(m,t,p) in enumerate(labels):
  x=10+(i%ncol)*width
  y=52+(i//ncol)*height
  icon=Image.open(p).convert('RGBA')
  d.rounded_rectangle((x,y,x+width-6,y+height-6),radius=7,fill='#2b3544')
  icon=icon.resize((80,80), Image.Resampling.NEAREST)
  im.paste(icon,(x+(width-80)//2,y),icon)
  f={'minecraft':'#b5e6ad','yuushya':'#f5bb90','rechiseled':'#9cd7f3'}[m]
  label=m[0].upper()+':'+t
  for j,ln in enumerate(textwrap.wrap(label,22)):
   d.text((x+(width-6)//2,y+81+14*j),ln,font=code,anchor='mt',fill=f)
 im.save(out/(name+'.png'))
show('facade','''
y red_bricks framed_bricks framed_bricks_alt mossy_bricks smoke_bricks black_bricks dark_square_bricks
m bricks granite r granite_bricks granite_brick_pattern granite_brick_paving red_sandstone_bricks red_nether_bricks_large_bricks
y pale_bricks pale_bricks_0 pale_bricks_1 pale_bricks_2 pale_bricks_3 orange_worn_concrete terracotta_cobblestone
y white_worn_concrete light_gray_worn_concrete mink_worn_concrete cream_worn_concrete reinforced_concrete top_reinforced_concrete wore_metal
y smooth_dark_stonetile smooth_stonetile smooth_sandtile smooth_marble gray_wall square_brick gray_tile
y black_acrylic blue_acrylic cyan_acrylic light_blue_acrylic gray_acrylic white_acrylic blue_metal
y black_windows_0 black_windows_1 black_windows_2 cyan_windows_0 gray_windows_1 white_windows_2 glass_rainshed
m gray_stained_glass light_gray_stained_glass cyan_stained_glass blue_stained_glass light_blue_stained_glass black_stained_glass tinted_glass
''')
show('steel','''r iron_block_bordered iron_block_chiseled iron_block_framed iron_block_gears iron_block_lines iron_block_patterned iron_block_pipes iron_block_plated iron_block_polished iron_block_processed iron_block_pulverized iron_block_reinforced iron_block_sheets iron_block_small_bricks iron_block_smooth
r iron_block_connecting_connecting iron_block_processed_connecting iron_block_lines_connecting iron_block_bordered_connecting iron_block_pipes_connecting iron_block_framed_connecting
r netherite_block_beams netherite_block_indented netherite_block_compacted netherite_block_small_tiles netherite_block_smooth coal_block_pillar coal_block_polished
r cobbled_deepslate_beams cobbled_deepslate_pillar cobbled_deepslate_stripes basalt_beams basalt_bordered_polished basalt_tiles blackstone_tiles
r andesite_tiles andesite_paving andesite_squares stone_big_tiles stone_smooth_large_tiles stone_smooth_tiles stone_bordered
r quartz_block_bordered quartz_block_rows quartz_block_small_tiles quartz_block_stripes quartz_block_tiles diorite_tiles diorite_paving
r lapis_block_polished lapis_block_smooth lapis_block_tiles glowstone_smooth glowstone_small_tiles glowstone_tiles glowstone_large_tiles
''')
show('industrial','''y asphalt asphalt_pbr ctm_alert_0 ctm_alert_1 ctm_alert_2 ctm_alert_3 ctm_alert_4
y steel_structure steel_structure_big_vertical steel_structure_big_horizontal steel_structure_vertical steel_structure_horizontal platform_metal iron_hollow_stairs_0
y pipe_vertical pipe_horizontal pipe_hub pipe_corner_bottom_left pipe_corner_top_left mounted_pipe_vertical mounted_pipe_horizontal
y soot_pipe soot_pipe_bottom soot_pipe_top soot_pipe_exhaust ventilator ventilator_outer_part rusty_ventilator
y generator power_house voltage_transformer power_distributor air_conditioning_condenser meshed_air_conditioning_condenser air_conditioner_floor
y crate crate_horizontal crate_vertical packed_crate package_0 package_1 big_package
y grille_0 grille_1 grille_2 scroll_door_0 scroll_door_1 road_fence iron_fence
y fire_extinguisher fire_hydrant cone warning_sign work_light fluorescent_lamp strip_light
y car_blue_part_a car_blue_part_b truck_head_blue truck_chassis_wheel normal_truck wheel wheel_
y drain drainage_channel road_marking_0 road_marking_1 road_marking_2 road_marking_3 road_marking_4
''')
show('interior','''r birch_planks_flooring oak_planks_flooring spruce_planks_flooring dark_oak_planks_flooring birch_planks_mosaic oak_planks_mosaic spruce_planks_mosaic
r oak_planks_small_tiles oak_planks_brick_paving oak_planks_diagonal_stripes spruce_planks_large_tiles spruce_planks_beams spruce_planks_crate spruce_planks_woven
y raw_oak_drawer raw_spruce_drawer raw_dark_oak_drawer raw_oak_vertical_drawer raw_spruce_vertical_drawer bookshelf decoration_bookshelf
y office_chair chair bar_stool couch cushion_armchair seat bench
y raw_oak_table oak_table average_table big_table marble_table oak_foldable_table classroom_desk
y monitor monitor_with_keyboard_and_mouse laptop pc_case printer desk_lamp_0 clock
y coffee_machine microwaver cold_juice_dispenser water_dispenser refrigerator decorated_refrigerator washing_machine
y vending_machine_blue_v vending_machine_gray_v vending_machine_red_v mug pizza plate piled_plate
y potted_evergreen potted_bush potted_tall_oak potted_fern floor_fan round_ceiling_lamp modern_lamp_ceiling
y inner_bed_0 inner_bed_1 bed_frame_0 toilet sink sink_ display_cabinet
''')

import json
def patch_mean(im, mask):
 rgb=[0,0,0]
 alpha=0
 for x,y in mask:
  v=im.getpixel((x,y))
  alpha+=v[-1]
  for i in range(3):rgb[i]+=v[i]*v[-1]
 return [round(v/max(1,alpha)) for v in rgb]
colors={}
top=[(x,y) for x in range(2,30) for y in range(1,15) if abs(x+.5-16)+2*abs(y+.5-8)<13]
left=[(x,y) for x in range(3,16) for y in range(8,31) if 8+(x-2)*.5<y<23+(x-2)*.5]
right=[(31-x,y) for x,y in left]
for p in sorted(root.glob('*.png')):
 ident=':'.join(p.stem.split('__')[:2])
 if ident in colors: continue
 im=Image.open(p).convert('RGBA')
 if im.size!=(32,32):im=im.resize((32,32),Image.Resampling.NEAREST)
 colors[ident]={key:patch_mean(im,mask) for key,mask in [('top',top),('left',left),('right',right)]}
 colors[ident]['all']=list(round(v) for v in ImageStat.Stat(im,im.getchannel('A')).mean[:3]) if im.getbbox() else [0,0,0]
(out/'icon_rgb.json').write_text(json.dumps(colors,separators=(',',':')),encoding='utf-8')
for k in ['yuushya:red_bricks','minecraft:bricks','rechiseled:granite_bricks','minecraft:white_concrete','yuushya:asphalt']:print(k,colors[k])
