"""Rich, walkable multi-floor interiors for the Volkswagen Wolfsburg Plant.

Zones included:
1. Main Entrance, Grand Reception & Double-Height VW Heritage Exhibition Hall (West Wing, F1-F2)
2. Employee Cafeteria / Werkskantine + Sunlit Waterfront Dining Annex (Central Wing, F1)
3. Employee Lounge, Coffee Bar, Library & Illuminated Aquarium (Central Wing, F2)
4. Employee Gym & E-Sports / Recreation Lounge (Central Wing, F3)
5. Executive Boardroom & Canal Observation Gallery (Central Wing, F4)
6. Employee Dormitory Wing: 8 Furnished Private Suites + Shared Laundry & Bath (West Wing, F3-F4)
7. Central Power Plant Turbine Hall & Panoramic Glass SCADA Control Room (Turbine Wing, F1-F4)
8. East Boiler Machinery Room, 1:1 Clay Car Design Studio & Engineering Archive (East Wing, F1-F4)
9. North Sawtooth-Roof VW Assembly Line, Welding Robots, Gantry Crane & QC Tunnel (North Hall)
10. 4 Glazed Panoramic Stairwell Towers (Towers 1-4) + Walkable Steel Skybridge + Substation
"""

from __future__ import annotations

import os
import sys
from typing import Optional

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from mc_builder import VoxelGrid


# ---------------------------------------------------------------------------
# Reusable Interior Building Helpers
# ---------------------------------------------------------------------------

def punch_archway(
    g: VoxelGrid,
    x1: int,
    y1: int,
    z1: int,
    x2: int,
    y2: int,
    z2: int,
) -> None:
    """Clear a walkable passage between two rooms."""
    g.fill(x1, y1, z1, x2, y2, z2, "minecraft:air")


def build_showcase_car(
    g: VoxelGrid,
    x0: int,
    y0: int,
    z0: int,
    body_block: str = "minecraft:red_concrete",
    slab_block: str = "minecraft:smooth_quartz_slab",
    facing_east: bool = True,
    stage: str = "complete",
) -> None:
    """Build a 5 (X) x 3 (Y) x 3 (Z) detailed VW vehicle or assembly-line stage."""
    # Clear bounding volume
    g.fill(x0, y0, z0, x0 + 4, y0 + 2, z0 + 2, "minecraft:air")

    # 4 wheels at corners (y = y0)
    for wx in (x0 + 1, x0 + 3):
        for wz in (z0, z0 + 2):
            g.set(wx, y0, wz, "minecraft:polished_deepslate")

    # Underbody chassis
    g.fill(x0, y0, z0 + 1, x0 + 4, y0, z0 + 1, "minecraft:gray_concrete")
    if stage == "chassis":
        g.fill(x0 + 1, y0 + 1, z0 + 1, x0 + 3, y0 + 1, z0 + 1, "yuushya:steel_structure")
        return

    shell = "minecraft:white_concrete" if stage == "primed" else body_block
    # Main lower body (y = y0 + 1)
    g.fill(x0, y0 + 1, z0, x0 + 4, y0 + 1, z0 + 2, shell)

    # Headlights & taillights
    front_x = x0 + 4 if facing_east else x0
    rear_x = x0 if facing_east else x0 + 4
    if stage == "complete":
        g.set(front_x, y0 + 1, z0, "minecraft:sea_lantern")
        g.set(front_x, y0 + 1, z0 + 2, "minecraft:sea_lantern")
        g.set(front_x, y0 + 1, z0 + 1, "minecraft:light_gray_concrete")
        g.set(rear_x, y0 + 1, z0, "minecraft:redstone_block")
        g.set(rear_x, y0 + 1, z0 + 2, "minecraft:redstone_block")
        g.set(rear_x, y0 + 1, z0 + 1, "minecraft:gray_concrete")
    else:
        g.fill(front_x, y0 + 1, z0, front_x, y0 + 1, z0 + 2, "minecraft:light_gray_concrete")

    # Cabin & Roof (y = y0 + 2)
    cab_x1 = x0 + 1
    cab_x2 = x0 + 3
    if stage in ("primed", "painted"):
        g.fill(cab_x1, y0 + 2, z0 + 1, cab_x2, y0 + 2, z0 + 1, shell)
    else:
        g.fill(cab_x1, y0 + 2, z0, cab_x2, y0 + 2, z0 + 2, "minecraft:tinted_glass")
        g.fill(cab_x1, y0 + 2, z0 + 1, cab_x2, y0 + 2, z0 + 1, shell)
        # Sleek roof cap using top/bottom slab
        roof_slab = "minecraft:smooth_quartz_slab" if body_block == "minecraft:white_concrete" else slab_block
        for rx in range(cab_x1, cab_x2 + 1):
            g.set(rx, y0 + 2, z0 + 1, roof_slab, {"type": "bottom", "waterlogged": "false"})


def build_stairwell_tower(
    g: VoxelGrid,
    x1: int,
    x2: int,
    z1: int,
    z2: int,
    z_window_inner: int,
    include_elevator: bool = True,
) -> None:
    """Populate a vertical tower (Towers 1-4) with panoramic switchback stairs & elevator."""
    # Clear core interior up to y=32 while keeping exterior shell intact
    g.fill(x1 + 1, 3, z1 + 1, x2 - 1, 32, z_window_inner, "minecraft:air")

    # Floor slabs at y=2, 9, 16, 23, 29 (leaving stairwell void on East side)
    stair_x1 = x2 - 4
    stair_x2 = x2 - 1
    stair_z1 = z1 + 2
    stair_z2 = min(z_window_inner - 2, z1 + 12)

    for fy in (2, 9, 16, 23):
        g.fill(x1 + 1, fy, z1 + 1, x2 - 1, fy, z_window_inner, "rechiseled:andesite_tiles")
        if fy > 2:
            # Carve stairwell opening
            g.fill(stair_x1, fy, stair_z1, stair_x2, fy, stair_z2, "minecraft:air")
            # Glass/iron railing around stairwell landing
            g.fill(stair_x1 - 1, fy + 1, stair_z1, stair_x1 - 1, fy + 1, stair_z2, "minecraft:iron_bars")
        # Ceiling lamps
        g.set((x1 + x2) // 2, fy + 6 if fy < 23 else 28, z_window_inner - 2, "yuushya:modern_lamp_ceiling")
        g.set(x1 + 2, fy + 6 if fy < 23 else 28, z1 + 4, "yuushya:round_ceiling_lamp")

    # Switchback stairs connecting y=2 -> 9 -> 16 -> 23
    flights = [(2, 9), (9, 16), (16, 23)]
    for y_bot, y_top in flights:
        # First half-flight going South (+Z) on left lane (stair_x1..stair_x1+1)
        steps = 4
        for i in range(steps):
            sy = y_bot + 1 + i
            sz = stair_z1 + 1 + i
            g.fill(stair_x1, sy, sz, stair_x1 + 1, sy, sz, "minecraft:smooth_quartz_stairs", {"facing": "south", "half": "bottom", "shape": "straight", "waterlogged": "false"})
        # Mid landing at y_bot + 4
        mid_z = stair_z1 + 1 + steps
        g.fill(stair_x1, y_bot + 4, mid_z, stair_x2, y_bot + 4, mid_z + 1, "minecraft:smooth_quartz")
        # Second half-flight going North (-Z) on right lane (stair_x2-1..stair_x2)
        for i in range(3):
            sy = y_bot + 5 + i
            sz = mid_z - 1 - i
            g.fill(stair_x2 - 1, sy, sz, stair_x2, sy, sz, "minecraft:smooth_quartz_stairs", {"facing": "north", "half": "bottom", "shape": "straight", "waterlogged": "false"})
        # Top landing connecting cleanly to floor y_top
        g.fill(stair_x2 - 1, y_top, stair_z1, stair_x2, y_top, stair_z1 + 1, "minecraft:smooth_quartz")

    # Optional decorative glass elevator shaft on West side of tower
    if include_elevator and (x2 - x1) >= 10:
        ex1, ez1 = x1 + 2, z1 + 3
        for y in range(3, 29):
            g.set(ex1, y, ez1, "yuushya:steel_structure")
            g.set(ex1 + 2, y, ez1, "yuushya:steel_structure")
            g.set(ex1, y, ez1 + 2, "yuushya:steel_structure")
            g.set(ex1 + 2, y, ez1 + 2, "yuushya:steel_structure")
            g.set(ex1 + 1, y, ez1, "minecraft:light_gray_stained_glass")
            g.set(ex1 + 1, y, ez1 + 2, "minecraft:light_gray_stained_glass")
        # Elevator cab parked at Floor 2 (y=10..12)
        g.fill(ex1 + 1, 10, ez1 + 1, ex1 + 1, 10, ez1 + 1, "minecraft:smooth_quartz")
        g.set(ex1 + 1, 13, ez1 + 1, "minecraft:sea_lantern")
        for cy in range(14, 29):
            g.set(ex1 + 1, cy, ez1 + 1, "minecraft:chain", {"axis": "y", "waterlogged": "false"})


# ---------------------------------------------------------------------------
# Individual Functional Zones
# ---------------------------------------------------------------------------

def build_west_exhibition_and_dorms(g: VoxelGrid) -> None:
    """West Wing (x=4..25, z=22..44): Lobby + Exhibition Hall (F1-F2) & Dorms (F3-F4)."""
    # Clear internal partition remnants from exterior fill_hollow blocks (x=5..24, z=23..43)
    g.fill(5, 3, 23, 24, 26, 43, "minecraft:air")
    g.fill(13, 27, 23, 24, 29, 41, "minecraft:air")

    # ---- ZONE 1: DOUBLE-HEIGHT VW HERITAGE EXHIBITION HALL & LOBBY (y=2..15) ----
    # Polished quartz & dark stone border floor
    g.fill(5, 2, 23, 24, 2, 43, "rechiseled:quartz_block_tiles")
    g.fill(5, 2, 23, 24, 2, 24, "yuushya:smooth_dark_stonetile")
    g.fill(5, 2, 42, 24, 2, 43, "yuushya:smooth_dark_stonetile")
    g.fill(12, 2, 25, 13, 2, 42, "minecraft:smooth_quartz")

    # Grand South Waterfront Entrance (punch x=7..10, y=3..6, z=44)
    punch_archway(g, 7, 3, 44, 10, 6, 44)
    g.fill(7, 5, 44, 10, 6, 44, "minecraft:light_gray_stained_glass")
    g.place_door(8, 3, 44, "minecraft:dark_oak_door", facing="north", hinge="left")
    g.place_door(9, 3, 44, "minecraft:dark_oak_door", facing="north", hinge="right")
    g.set(6, 3, 45, "yuushya:potted_evergreen")
    g.set(11, 3, 45, "yuushya:potted_evergreen")

    # Reception Desk (x=6..10, z=38..40)
    g.fill(6, 3, 39, 10, 3, 39, "minecraft:smooth_quartz")
    g.fill(6, 3, 38, 6, 3, 39, "minecraft:smooth_quartz")
    g.set(8, 4, 39, "yuushya:monitor_with_keyboard_and_mouse")
    g.set(9, 4, 39, "yuushya:desk_lamp_0")
    g.set(8, 3, 38, "yuushya:office_chair")
    g.set(5, 3, 38, "yuushya:potted_bamboo")
    g.set(5, 5, 36, "yuushya:clock")

    # 3 Illuminated Car Display Turntables
    car_specs = [
        (7, 29, "minecraft:light_blue_concrete", "minecraft:smooth_quartz_slab", True),   # Classic Blue Beetle
        (16, 33, "minecraft:red_concrete", "minecraft:stone_brick_slab", False),          # Red Golf GTI
        (16, 25, "minecraft:white_concrete", "minecraft:polished_andesite_slab", True),   # White ID. Electric
    ]
    for cx, cz, body, slab, east in car_specs:
        # Turntable podium inset into floor
        g.fill(cx - 1, 2, cz - 1, cx + 5, 2, cz + 3, "minecraft:smooth_quartz")
        for lx in (cx - 1, cx + 5):
            for lz in (cz - 1, cz + 3):
                g.set(lx, 2, lz, "minecraft:sea_lantern")
        build_showcase_car(g, cx, 3, cz, body_block=body, slab_block=slab, facing_east=east, stage="complete")

    # Museum heritage showcases & lounge seating along walls
    g.set(23, 3, 38, "yuushya:display_cabinet")
    g.set(23, 3, 39, "yuushya:glass_showcase")
    g.set(23, 3, 40, "yuushya:display_cabinet")
    g.set(23, 3, 27, "yuushya:bookshelf")
    g.set(23, 3, 28, "yuushya:globe")
    g.set(23, 3, 29, "yuushya:wheel")
    g.set(13, 3, 41, "yuushya:bench")
    g.set(14, 3, 41, "yuushya:bench")
    g.set(20, 3, 41, "yuushya:potted_oak_sprout")
    g.set(22, 5, 43, "yuushya:mounted_tv_online")

    # Mezzanine Viewing Balcony (y=9..15 along North z=23..26 & West x=5..8)
    g.fill(5, 9, 23, 24, 9, 26, "rechiseled:oak_planks_flooring")
    g.fill(5, 9, 27, 8, 9, 36, "rechiseled:oak_planks_flooring")
    # Glass balustrade railings
    g.fill(9, 10, 26, 24, 10, 26, "minecraft:glass_pane")
    g.fill(8, 10, 27, 8, 10, 36, "minecraft:glass_pane")
    g.fill(5, 10, 36, 7, 10, 36, "minecraft:glass_pane")
    # Balcony staircase from Lobby (x=10..12, z=27..33)
    for step in range(6):
        g.set(6, 3 + step, 37 - step, "minecraft:smooth_quartz_stairs", {"facing": "north", "half": "bottom", "shape": "straight", "waterlogged": "false"})
    # Mezzanine seating & plants
    g.set(11, 10, 24, "yuushya:bench")
    g.set(12, 10, 24, "yuushya:bench")
    g.set(18, 10, 24, "yuushya:couch")
    g.set(19, 10, 24, "yuushya:marble_table")
    g.set(20, 10, 24, "yuushya:couch")
    g.set(5, 10, 23, "yuushya:potted_maple_sprout")

    # Exhibition Hall ceiling lights at y=15 (under y=16 slab)
    for lx in (9, 15, 21):
        for lz in (28, 34, 40):
            g.set(lx, 15, lz, "yuushya:ring_light")
    g.set(15, 15, 33, "minecraft:sea_lantern")

    # Connections: East into Tower 1 (F1 & F2) and North into Assembly Hall (F1)
    punch_archway(g, 25, 3, 28, 26, 6, 31)
    punch_archway(g, 25, 10, 28, 26, 13, 31)
    punch_archway(g, 14, 3, 22, 17, 6, 22)

    # ---- ZONE 6: EMPLOYEE DORMITORY WING (F3: y=17..22, F4: y=24..26/28) ----
    dorm_floors = [
        (16, 22, ("minecraft:blue_bed", "minecraft:light_blue_bed", "minecraft:red_bed", "minecraft:white_bed")),
        (23, 26, ("minecraft:light_blue_bed", "minecraft:gray_bed", "minecraft:blue_bed", "minecraft:red_bed")),
    ]
    for floor_y, ceil_y, bed_colors in dorm_floors:
        room_y = floor_y + 1
        # Floor & ceiling slab
        g.fill(5, floor_y, 23, 24, floor_y, 43, "rechiseled:birch_planks_flooring")
        if floor_y == 16:
            g.fill(5, 23, 23, 24, 23, 43, "yuushya:cream_worn_concrete")
        else:
            # Ensure clean ceiling under West roof (y=27) and Buttress roof (y=30)
            g.fill(5, 27, 23, 12, 27, 43, "yuushya:reinforced_concrete")
            g.fill(13, 29, 23, 24, 29, 41, "yuushya:cream_worn_concrete")

        # Central corridor (z=32..34)
        g.fill(5, floor_y, 32, 24, floor_y, 34, "rechiseled:oak_planks_flooring")
        for cx in (8, 14, 20):
            g.set(cx, ceil_y, 33, "yuushya:modern_lamp_ceiling")
        g.set(5, room_y, 33, "yuushya:potted_evergreen")
        # Connect corridor east into Tower 1
        punch_archway(g, 25, room_y, 32, 26, room_y + 2, 34)

        # Corridor partition walls (z=31 and z=35) and room dividers (x=12, x=20)
        wall_top = ceil_y
        g.fill(5, room_y, 31, 24, wall_top, 31, "yuushya:cream_worn_concrete")
        g.fill(5, room_y, 35, 24, wall_top, 35, "yuushya:cream_worn_concrete")
        g.fill(12, room_y, 23, 12, wall_top, 30, "yuushya:cream_worn_concrete")
        g.fill(20, room_y, 23, 20, wall_top, 30, "yuushya:cream_worn_concrete")
        g.fill(12, room_y, 36, 12, wall_top, 43, "yuushya:cream_worn_concrete")
        g.fill(20, room_y, 36, 20, wall_top, 43, "yuushya:cream_worn_concrete")

        # 4 Private Dorm Suites per floor
        suites = [
            # (x1, x2, z1, z2, door_x, door_z, door_facing, bed_color, is_north)
            (5, 11, 23, 30, 8, 31, "south", bed_colors[0], True),
            (13, 19, 23, 30, 16, 31, "south", bed_colors[1], True),
            (5, 11, 36, 43, 8, 35, "north", bed_colors[2], False),
            (13, 19, 36, 43, 16, 35, "north", bed_colors[3], False),
        ]
        for sx1, sx2, sz1, sz2, dx, dz, dfacing, bed_blk, is_north in suites:
            g.place_door(dx, room_y, dz, "minecraft:spruce_door", facing=dfacing, hinge="left")
            if is_north:
                # Bed against North wall
                g.place_bed(sx1 + 1, room_y, sz1 + 1, bed_blk, facing="north")
                g.set(sx1 + 2, room_y, sz1, "yuushya:raw_oak_drawer")
                g.set(sx1 + 2, room_y + 1, sz1, "yuushya:desk_lamp_0")
                # Study desk against East/West inner corner
                g.set(sx2, room_y, sz1, "yuushya:birch_table")
                g.set(sx2, room_y + 1, sz1, "yuushya:laptop")
                g.set(sx2, room_y, sz1 + 1, "yuushya:office_chair")
                g.set(sx2, room_y, sz1 + 3, "yuushya:bookshelf")
                g.set(sx1, room_y, sz1 + 4, "yuushya:raw_spruce_drawer")
                g.set(sx1, room_y + 1, sz1 + 4, "yuushya:potted_sakura_sprout")
                g.set(sx1 + 3, room_y, sz1 + 3, "minecraft:light_gray_carpet")
                g.set(sx1 + 4, room_y, sz1 + 3, "minecraft:light_gray_carpet")
            else:
                # Bed against South wall
                g.place_bed(sx1 + 1, room_y, sz2 - 1, bed_blk, facing="south")
                g.set(sx1 + 2, room_y, sz2, "yuushya:raw_oak_drawer")
                g.set(sx1 + 2, room_y + 1, sz2, "yuushya:desk_lamp_0")
                g.set(sx2, room_y, sz2, "yuushya:birch_table")
                g.set(sx2, room_y + 1, sz2, "yuushya:laptop")
                g.set(sx2, room_y, sz2 - 1, "yuushya:office_chair")
                g.set(sx2, room_y, sz2 - 3, "yuushya:bookshelf")
                g.set(sx1, room_y, sz2 - 4, "yuushya:raw_spruce_drawer")
                g.set(sx1, room_y + 1, sz2 - 4, "yuushya:potted_oak_sprout")
                g.set(sx1 + 3, room_y, sz2 - 3, "minecraft:light_blue_carpet")
                g.set(sx1 + 4, room_y, sz2 - 3, "minecraft:light_blue_carpet")
            g.set((sx1 + sx2) // 2, ceil_y, (sz1 + sz2) // 2, "yuushya:round_ceiling_lamp")
            g.set(sx1 + 3, room_y + 2, sz1 if is_north else sz2, "yuushya:air_conditioner")

        # Shared Laundry Room (x=21..24, z=23..30)
        g.fill(21, floor_y, 23, 24, floor_y, 30, "rechiseled:quartz_block_tiles")
        g.place_door(22, room_y, 31, "minecraft:birch_door", facing="south")
        for wx in (21, 22, 23):
            g.set(wx, room_y, 23, "yuushya:washing_machine")
        g.set(24, room_y, 25, "yuushya:sink")
        g.set(24, room_y, 26, "yuushya:raw_birch_drawer")
        g.set(22, ceil_y, 26, "yuushya:round_ceiling_lamp")

        # Shared Washroom / Restroom (x=21..24, z=36..43)
        g.fill(21, floor_y, 36, 24, floor_y, 43, "rechiseled:quartz_block_tiles")
        g.place_door(22, room_y, 35, "minecraft:birch_door", facing="north")
        # Toilet stalls along South wall
        g.fill(22, room_y, 40, 22, room_y + 1, 43, "yuushya:white_worn_concrete")
        g.set(21, room_y, 42, "yuushya:toilet")
        g.set(24, room_y, 42, "yuushya:toilet")
        g.place_door(21, room_y, 40, "minecraft:birch_door", facing="north")
        g.place_door(24, room_y, 40, "minecraft:birch_door", facing="north")
        g.set(24, room_y, 37, "yuushya:sink")
        g.set(24, room_y + 1, 37, "yuushya:mirror")
        g.set(24, room_y, 38, "yuushya:sink")
        g.set(24, room_y + 1, 38, "yuushya:mirror")
        g.set(22, ceil_y, 38, "minecraft:sea_lantern")


def build_central_canteen_lounge_gym_boardroom(g: VoxelGrid) -> None:
    """Central Wing (x=40..56, z=22..44 + Annex z=45..52): Cafeteria, Lounge, Gym, Boardroom."""
    # Clear internal partition remnants from exterior bay fill_hollow calls
    g.fill(40, 3, 23, 56, 28, 43, "minecraft:air")
    g.fill(43, 3, 45, 55, 10, 51, "minecraft:air")

    # Floor slabs across Central Wing
    for fy in (2, 9, 16, 23):
        g.fill(40, fy, 23, 56, fy, 43, "yuushya:cream_worn_concrete")
    g.fill(40, 29, 23, 56, 29, 41, "yuushya:cream_worn_concrete")

    # Connect every floor of Central Wing to Tower 1 (x=39) and Tower 2 (x=57)
    for fy in (3, 10, 17, 24):
        punch_archway(g, 39, fy, 30, 40, fy + 2, 32)
        punch_archway(g, 56, fy, 30, 57, fy + 2, 32)

    # ---- ZONE 2: F1 EMPLOYEE CAFETERIA / WERKSKANTINE (y=3..8) + WATERFRONT ANNEX ----
    g.fill(40, 2, 23, 56, 2, 43, "rechiseled:oak_planks_flooring")
    g.fill(40, 2, 23, 56, 2, 28, "yuushya:smooth_stonetile")

    # Kitchen line (z=23..24) & serving counter (z=27)
    g.fill(41, 3, 23, 55, 3, 23, "minecraft:smooth_quartz")
    g.set(42, 3, 23, "yuushya:gas_stove_block")
    g.set(43, 3, 23, "yuushya:gas_stove_block")
    g.set(45, 3, 23, "minecraft:smoker")
    g.set(46, 3, 23, "minecraft:blast_furnace")
    g.set(48, 3, 23, "yuushya:sink")
    g.set(49, 3, 23, "yuushya:sink")
    g.set(51, 4, 23, "yuushya:microwaver")
    g.set(53, 3, 23, "yuushya:refrigerator")
    g.set(54, 3, 23, "yuushya:refrigerator")
    # Serving counter (z=27) with open pass-throughs at ends
    g.fill(42, 3, 27, 54, 3, 27, "minecraft:smooth_quartz")
    g.set(43, 4, 27, "yuushya:display_cabinet")
    g.set(45, 4, 27, "yuushya:piled_plate")
    g.set(47, 4, 27, "yuushya:beef_plate")
    g.set(50, 4, 27, "yuushya:coffee_machine")
    g.set(52, 4, 27, "yuushya:cold_juice_dispenser")

    # Main Dining Tables (6 sets)
    for tx in (43, 48, 53):
        for tz in (33, 38):
            g.set(tx, 3, tz, "yuushya:oak_table")
            g.set(tx, 4, tz, "yuushya:beef_plate" if tx != 48 else "yuushya:paper_cup")
            g.set(tx - 1, 3, tz, "yuushya:chair")
            g.set(tx + 1, 3, tz, "yuushya:chair")
    # Vending machines & recycle bins
    g.set(40, 3, 35, "yuushya:vending_machine_blue_v")
    g.set(40, 3, 37, "yuushya:vending_machine_red_v")
    g.set(40, 3, 39, "yuushya:recycle_bin_0")
    g.set(56, 3, 35, "yuushya:potted_bamboo")
    g.set(56, 3, 41, "yuushya:potted_bamboo")

    # Open archway to North Assembly Hall & Wide Archway to Waterfront Annex
    punch_archway(g, 41, 3, 22, 43, 6, 22)
    punch_archway(g, 46, 3, 44, 52, 6, 45)
    g.fill(43, 2, 45, 55, 2, 51, "rechiseled:birch_planks_flooring")
    # Waterfront café bar & tables overlooking canal
    g.fill(44, 3, 50, 47, 3, 50, "minecraft:smooth_quartz")
    for sx in (44, 45, 46, 47):
        g.set(sx, 3, 49, "yuushya:bar_stool")
    g.set(51, 3, 48, "yuushya:birch_table")
    g.set(50, 3, 48, "yuushya:chair")
    g.set(52, 3, 48, "yuushya:chair")
    g.set(51, 4, 48, "yuushya:paper_cup")
    g.set(54, 3, 46, "yuushya:potted_evergreen")
    g.set(49, 10, 48, "yuushya:hanging_light")
    for lx in (44, 48, 53):
        for lz in (26, 35, 41):
            g.set(lx, 8, lz, "yuushya:round_ceiling_lamp")

    # ---- ZONE 3: F2 EMPLOYEE LOUNGE, LIBRARY & AQUARIUM (y=10..15) ----
    g.fill(40, 9, 23, 56, 9, 43, "rechiseled:spruce_planks_flooring")
    g.fill(43, 10, 31, 49, 10, 36, "minecraft:light_gray_carpet")
    g.fill(44, 10, 32, 48, 10, 35, "minecraft:blue_carpet")
    # Media & bookshelf wall along North (z=23)
    for bx in (42, 43, 44, 52, 53, 54):
        g.set(bx, 10, 23, "yuushya:bookshelf")
        g.set(bx, 11, 23, "yuushya:decoration_bookshelf")
    g.fill(46, 10, 23, 50, 12, 23, "minecraft:black_concrete")
    g.set(48, 11, 24, "yuushya:tv_online")
    # Sofa & armchair conversation clusters
    for sx in (45, 46, 47, 49, 50):
        g.set(sx, 10, 29, "yuushya:couch")
    g.set(46, 10, 33, "yuushya:marble_table")
    g.set(47, 10, 33, "yuushya:marble_table")
    g.set(46, 11, 33, "yuushya:paper_cup")
    g.set(44, 10, 37, "yuushya:cushion_armchair")
    g.set(48, 10, 37, "yuushya:cushion_armchair")
    g.set(45, 10, 40, "yuushya:couch")
    g.set(46, 10, 40, "yuushya:couch")
    # Coffee bar & illuminated aquarium along East side (x=53..55)
    g.fill(54, 10, 26, 55, 10, 30, "minecraft:smooth_quartz")
    g.set(55, 11, 27, "yuushya:coffee_machine")
    g.set(53, 10, 28, "yuushya:bar_stool")
    g.set(53, 10, 29, "yuushya:bar_stool")
    g.set(55, 10, 33, "yuushya:vending_machine_gray_v")
    # Aquarium tank (x=54..55, z=36..41, y=10..12)
    g.fill(54, 10, 36, 55, 12, 41, "minecraft:light_blue_stained_glass")
    g.fill(55, 11, 37, 55, 11, 40, "minecraft:water", {"level": "0"})
    g.set(55, 10, 38, "minecraft:sea_lantern")
    g.set(55, 10, 39, "minecraft:sea_lantern")
    g.set(41, 10, 41, "yuushya:potted_fern")
    g.set(41, 10, 24, "yuushya:potted_maple_sprout")
    for lx in (44, 48, 52):
        for lz in (28, 38):
            g.set(lx, 15, lz, "yuushya:round_ceiling_lamp")

    # ---- ZONE 4: F3 EMPLOYEE GYM & E-SPORTS RECREATION LOUNGE (y=17..22) ----
    g.fill(40, 16, 23, 48, 16, 43, "yuushya:smooth_dark_stonetile")
    g.fill(49, 16, 23, 56, 16, 43, "rechiseled:oak_planks_flooring")
    # Gym treadmills (3 units at x=41..46, z=25)
    for tx in (41, 43, 45):
        g.set(tx, 17, 24, "minecraft:black_concrete")
        g.set(tx, 17, 25, "minecraft:black_concrete")
        g.set(tx, 18, 24, "yuushya:monitor")
    # Dumbbell weight rack & mirror wall
    g.fill(41, 17, 36, 44, 17, 36, "minecraft:iron_bars")
    g.set(41, 17, 38, "minecraft:anvil")
    g.set(43, 17, 38, "minecraft:anvil")
    g.fill(40, 18, 24, 40, 19, 28, "minecraft:light_blue_stained_glass")
    # Gym lockers & AC
    for lz in (38, 39, 40, 41):
        g.set(46, 17, lz, "yuushya:raw_spruce_drawer")
        g.set(46, 18, lz, "yuushya:raw_spruce_drawer")
    g.set(43, 20, 23, "yuushya:air_conditioner")
    # E-Sports & Game half (x=50..55)
    for gz in (25, 27, 29):
        g.set(55, 17, gz, "yuushya:oak_table")
        g.set(55, 18, gz, "yuushya:monitor_with_keyboard_and_mouse")
        g.set(54, 17, gz, "yuushya:gaming_chair")
    # Ping-pong / game table
    g.fill(51, 17, 35, 53, 17, 38, "minecraft:cyan_carpet")
    g.set(50, 17, 36, "yuushya:bench")
    g.set(54, 17, 36, "yuushya:bench")
    g.set(55, 17, 41, "yuushya:vending_machine_blue_v")
    for lx in (44, 52):
        for lz in (27, 37):
            g.set(lx, 22, lz, "yuushya:fluorescent_lamp")

    # ---- ZONE 5: F4 EXECUTIVE BOARDROOM & SKY GALLERY (y=24..28) ----
    g.fill(40, 23, 23, 56, 23, 43, "rechiseled:dark_oak_planks_flooring")
    g.fill(43, 24, 27, 53, 24, 37, "minecraft:blue_carpet")
    # Long executive conference table
    g.fill(45, 24, 31, 51, 24, 33, "yuushya:dark_oak_table")
    for cx in (45, 47, 49, 51):
        g.set(cx, 24, 30, "yuushya:office_chair")
        g.set(cx, 24, 34, "yuushya:office_chair")
    g.set(44, 24, 32, "yuushya:office_chair")
    g.set(52, 24, 32, "yuushya:office_chair")
    # Presentation wall
    g.fill(46, 25, 23, 50, 26, 23, "yuushya:blackboard")
    g.set(48, 25, 24, "yuushya:mounted_tv_online")
    # Canal sky observation seating along South parapet louver slits (z=40..42)
    g.set(44, 24, 40, "yuushya:bench")
    g.set(51, 24, 40, "yuushya:bench")
    g.set(41, 24, 24, "yuushya:potted_evergreen")
    g.set(55, 24, 24, "yuushya:potted_evergreen")
    for lx in (45, 51):
        for lz in (28, 36):
            g.set(lx, 28, lz, "yuushya:strip_light")


def build_turbine_control_east_and_assembly(g: VoxelGrid) -> None:
    """Turbine Wing (x=71..91), East Wing (x=105..132), Towers 1-4, & North Assembly Hall."""
    # ---- 10. 4 GLAZED PANORAMIC STAIRWELL TOWERS ----
    build_stairwell_tower(g, x1=26, x2=39, z1=22, z2=46, z_window_inner=44, include_elevator=True)
    build_stairwell_tower(g, x1=57, x2=70, z1=22, z2=46, z_window_inner=44, include_elevator=True)
    build_stairwell_tower(g, x1=92, x2=104, z1=20, z2=40, z_window_inner=38, include_elevator=False)
    build_stairwell_tower(g, x1=115, x2=126, z1=20, z2=40, z_window_inner=38, include_elevator=False)

    # ---- ZONE 7: CENTRAL TURBINE HALL & GLASS CONTROL ROOM (x=71..91, z=21..33) ----
    g.fill(71, 3, 21, 90, 28, 33, "minecraft:air")
    g.fill(71, 2, 21, 90, 2, 33, "rechiseled:andesite_tiles")
    # Yellow-black safety walkway down middle
    g.fill(71, 2, 27, 90, 2, 27, "yuushya:warning_slab")

    # Two Monumental Steam Turbine-Generators (z=23..25 & z=29..31)
    for tz in (23, 29):
        g.fill(74, 3, tz, 88, 5, tz + 2, "rechiseled:iron_block_plated")
        g.fill(76, 4, tz, 79, 6, tz + 2, "minecraft:waxed_copper_block")
        g.fill(81, 4, tz, 84, 6, tz + 2, "rechiseled:copper_block_gears")
        g.set(75, 6, tz + 1, "yuushya:generator")
        g.set(86, 6, tz + 1, "yuushya:generator")
        g.fill(74, 4, tz + 1, 74, 4, tz + 1, "minecraft:blast_furnace")
        g.fill(77, 7, tz + 1, 83, 7, tz + 1, "rechiseled:iron_block_pipes")
        g.set(80, 5, tz + 1, "minecraft:ochre_froglight")

    # Elevated inspection catwalk at y=10 linking Tower 2 & Tower 3
    g.fill(71, 10, 27, 91, 10, 28, "yuushya:steel_structure")
    g.fill(71, 11, 26, 91, 11, 26, "minecraft:iron_bars")
    g.fill(71, 11, 29, 91, 11, 29, "minecraft:iron_bars")
    for fy in (3, 10):
        punch_archway(g, 70, fy, 26, 71, fy + 2, 29)
        punch_archway(g, 91, fy, 26, 92, fy + 2, 29)

    # Restore glazed curtain wall on South face (z=34) of Turbine & Control Room
    for x in range(76, 91):
        for y in range(6, 28):
            if x % 3 == 0 or y % 4 == 0:
                g.set(x, y, 34, "yuushya:steel_structure")
            else:
                g.set(x, y, 34, "minecraft:light_gray_stained_glass")

    # Floor 3 Control Room (y=17..22)
    g.fill(75, 16, 21, 90, 16, 33, "yuushya:smooth_dark_stonetile")
    g.fill(75, 23, 21, 90, 23, 33, "yuushya:cream_worn_concrete")
    # SCADA Giant Wall Display along North wall (z=21)
    g.fill(78, 18, 21, 87, 20, 21, "minecraft:black_concrete")
    for sx in (79, 82, 85):
        g.set(sx, 19, 21, "minecraft:sea_lantern")
        g.set(sx + 1, 19, 21, "minecraft:redstone_lamp")
    g.set(83, 21, 21, "yuushya:round_clock")
    # Curved operator consoles
    for cx in range(78, 88, 2):
        g.set(cx, 17, 25, "minecraft:polished_deepslate_stairs", {"facing": "south", "half": "top", "shape": "straight", "waterlogged": "false"})
        g.set(cx, 18, 25, "yuushya:monitor_with_keyboard_and_mouse")
        g.set(cx, 17, 26, "yuushya:office_chair")
    # Server racks along West wall (x=76)
    for sz in (23, 25, 27, 29):
        g.fill(76, 17, sz, 76, 19, sz, "yuushya:a_metal_blindwall_1")
    for lx in (79, 85):
        for lz in (24, 30):
            g.set(lx, 22, lz, "yuushya:fluorescent_lamp")

    # Floor 4 Upper Observation Lounge (y=24..28 under white sawtooth skylights)
    g.fill(75, 24, 23, 90, 24, 31, "minecraft:light_gray_carpet")
    g.set(80, 24, 27, "yuushya:couch")
    g.set(81, 24, 27, "yuushya:couch")
    g.set(84, 24, 27, "yuushya:marble_table")
    g.set(86, 24, 27, "yuushya:potted_evergreen")
    # Connections on F3 & F4 + Walkable Skybridge (x=74..92, z=37..40, y=18..21)
    punch_archway(g, 70, 17, 26, 75, 19, 29)
    punch_archway(g, 90, 17, 26, 92, 19, 29)
    punch_archway(g, 70, 24, 26, 75, 26, 29)
    punch_archway(g, 90, 24, 26, 92, 26, 29)
    # Hollow skybridge interior & connect to Control Room corridor / Tower 2 & 3
    g.fill(75, 19, 38, 91, 20, 39, "minecraft:air")
    g.fill(75, 18, 38, 91, 18, 39, "yuushya:smooth_dark_stonetile")
    for sx in (78, 83, 88):
        g.set(sx, 20, 38, "yuushya:strip_light")
    punch_archway(g, 70, 19, 38, 75, 20, 39)
    punch_archway(g, 91, 19, 38, 92, 20, 39)

    # ---- ZONE 8: EAST BOILER ROOM, 1:1 CLAY CAR DESIGN STUDIO & ARCHIVE (x=105..114 & x=127..132) ----
    g.fill(105, 3, 21, 114, 28, 37, "minecraft:air")
    for fy in (2, 16, 23):
        g.fill(105, fy, 21, 114, fy, 37, "rechiseled:quartz_block_tiles" if fy >= 16 else "rechiseled:andesite_tiles")
    g.fill(105, 29, 21, 114, 29, 37, "yuushya:cream_worn_concrete")
    # F1-F2 Coal Hopper & Boiler Equipment
    for bx in (107, 111):
        g.fill(bx, 3, 24, bx + 1, 6, 26, "minecraft:blast_furnace")
        g.fill(bx, 7, 24, bx + 1, 8, 26, "minecraft:hopper")
        g.set(bx, 3, 30, "yuushya:gas_tank")
        g.set(bx + 1, 3, 32, "yuushya:generator")
    # F3 Automotive Styling & Clay Modeling Studio (y=17..22)
    g.fill(107, 17, 27, 112, 17, 31, "minecraft:smooth_quartz")
    build_showcase_car(g, 107, 18, 28, body_block="minecraft:terracotta", slab_block="minecraft:brick_slab", facing_east=True, stage="painted")
    g.set(106, 17, 23, "yuushya:oak_table")
    g.set(106, 18, 23, "yuushya:monitor_with_keyboard_and_mouse")
    g.set(107, 17, 23, "yuushya:printer")
    g.set(106, 17, 24, "yuushya:office_chair")
    g.fill(109, 18, 21, 112, 19, 21, "yuushya:blackboard")
    g.set(109, 22, 29, "yuushya:fluorescent_lamp")
    # F4 Engineering Archive & Meeting Room (y=24..28)
    for bx in (106, 108, 110, 112):
        g.set(bx, 24, 23, "yuushya:bookshelf")
        g.set(bx, 25, 23, "yuushya:bookshelf")
    g.fill(108, 24, 29, 111, 24, 30, "yuushya:birch_table")
    g.set(109, 25, 29, "yuushya:globe")
    g.set(108, 24, 28, "yuushya:office_chair")
    g.set(110, 24, 31, "yuushya:office_chair")
    g.set(109, 28, 29, "yuushya:round_ceiling_lamp")

    # Connect Tower 3 <-> East Wing <-> Tower 4 <-> East Annex
    for fy in (3, 17, 24):
        punch_archway(g, 104, fy, 26, 105, fy + 2, 29)
        punch_archway(g, 114, fy, 26, 115, fy + 2, 29)
    punch_archway(g, 126, 3, 26, 127, 5, 29)
    # East Annex Archive & Parts Storage (x=127..132, z=23..37, y=3..24)
    g.fill(127, 3, 23, 132, 24, 37, "minecraft:air")
    g.fill(127, 2, 23, 132, 2, 37, "yuushya:smooth_stonetile")
    for cz in (25, 28, 31, 34):
        g.set(131, 3, cz, "yuushya:packed_crate")
        g.set(131, 4, cz, "yuushya:crate")
    g.set(129, 10, 30, "yuushya:fluorescent_lamp")

    # ---- ZONE 9: NORTH SAWTOOTH VW ASSEMBLY LINE & ROBOTICS HALL (x=5..127, z=3..21, y=3..19) ----
    g.fill(5, 3, 3, 127, 19, 21, "minecraft:air")
    g.fill(5, 2, 3, 127, 2, 21, "yuushya:smooth_stonetile")
    g.fill(5, 2, 6, 127, 2, 6, "minecraft:yellow_concrete")
    g.fill(5, 2, 17, 127, 2, 17, "minecraft:yellow_concrete")

    # Main Assembly Conveyor Track (x=10..118, z=10..13)
    g.fill(10, 2, 10, 118, 2, 13, "minecraft:deepslate_tiles")
    g.fill(10, 3, 9, 118, 3, 9, "minecraft:polished_andesite_slab", {"type": "bottom", "waterlogged": "false"})
    g.fill(10, 3, 14, 118, 3, 14, "minecraft:polished_andesite_slab", {"type": "bottom", "waterlogged": "false"})

    # 6 Progressive Vehicles on the Assembly Line
    assembly_line = [
        (14, "minecraft:gray_concrete", "minecraft:polished_andesite_slab", "chassis"),
        (32, "minecraft:white_concrete", "minecraft:smooth_quartz_slab", "primed"),
        (50, "minecraft:light_blue_concrete", "minecraft:smooth_quartz_slab", "painted"),
        (68, "minecraft:red_concrete", "minecraft:stone_brick_slab", "complete"),
        (86, "minecraft:yellow_concrete", "minecraft:smooth_quartz_slab", "complete"),
        (104, "minecraft:white_concrete", "minecraft:smooth_quartz_slab", "complete"),
    ]
    for vx, vbody, vslab, vstage in assembly_line:
        build_showcase_car(g, vx, 3, 10, body_block=vbody, slab_block=vslab, facing_east=True, stage=vstage)

    # QC Illuminated Light Tunnel over final car (x=101..111)
    for tx in (102, 105, 108, 110):
        g.fill(tx, 3, 9, tx, 7, 9, "minecraft:white_concrete")
        g.fill(tx, 3, 14, tx, 7, 14, "minecraft:white_concrete")
        g.fill(tx, 7, 9, tx, 7, 14, "minecraft:sea_lantern")

    # 6 Orange Articulated Welding Robot Arms flanking conveyor
    for rx in (24, 42, 60):
        for rz, dir_in in ((8, 1), (15, -1)):
            g.set(rx, 3, rz, "minecraft:orange_concrete")
            g.set(rx, 4, rz, "yuushya:steel_structure")
            g.set(rx, 5, rz, "minecraft:orange_concrete")
            g.set(rx, 5, rz + dir_in, "minecraft:end_rod", {"facing": "south" if dir_in > 0 else "north"})

    # Overhead Yellow Gantry Crane (x=56..61, z=4..20, y=14..17)
    g.fill(56, 16, 4, 56, 16, 20, "minecraft:yellow_concrete")
    g.fill(60, 16, 4, 60, 16, 20, "minecraft:yellow_concrete")
    g.fill(56, 15, 11, 60, 15, 12, "yuushya:steel_structure")
    for hy in range(11, 15):
        g.set(58, hy, 11, "minecraft:chain", {"axis": "y", "waterlogged": "false"})

    # Parts Racks, Tires & Logistics along North & South aisles
    for px in range(12, 120, 14):
        g.set(px, 3, 4, "yuushya:packed_crate")
        g.set(px + 1, 3, 4, "yuushya:crate")
        g.set(px + 1, 4, 4, "yuushya:truck_wheel")
        g.set(px + 3, 3, 19, "yuushya:gas_tank")
        g.set(px + 4, 3, 19, "minecraft:crafting_table")
        g.set(px + 5, 3, 19, "minecraft:anvil")
    # Hanging industrial fluorescent lights
    for lx in range(12, 124, 10):
        g.set(lx, 17, 8, "yuushya:fluorescent_lamp")
        g.set(lx, 17, 15, "yuushya:fluorescent_lamp")

    # Punch connections from Assembly Hall into Towers 1, 2, 3, 4 & Central Wing
    for px in (31, 62, 97, 120):
        punch_archway(g, px, 3, 20, px + 2, 6, 22)

    # ---- BONUS WATERFRONT SUBSTATION & COOLING TOWER PUMP BASEMENT ----
    # Pump/Transformer Shed (x=67..77, z=47..52, y=3..10)
    g.fill(67, 3, 47, 77, 10, 52, "minecraft:air")
    g.fill(67, 2, 47, 77, 2, 52, "rechiseled:andesite_tiles")
    g.set(69, 3, 48, "yuushya:generator")
    g.set(71, 3, 48, "yuushya:generator")
    g.fill(74, 3, 48, 76, 5, 48, "yuushya:a_metal_blindwall_1")
    g.set(72, 10, 49, "yuushya:fluorescent_lamp")
    # Cooling Tower Podium Pump Room (x=79..111, z=40..49, y=3..8)
    g.fill(79, 3, 40, 111, 8, 49, "minecraft:air")
    g.fill(79, 2, 40, 111, 2, 49, "rechiseled:andesite_tiles")
    for px in (82, 89, 98, 105):
        g.fill(px, 3, 43, px + 1, 5, 45, "rechiseled:iron_block_pipes")
        g.set(px, 3, 47, "yuushya:generator")
        g.set(px, 8, 44, "yuushya:fluorescent_lamp")
    punch_archway(g, 95, 3, 40, 97, 5, 40)


def populate_wolfsburg_interior(g: VoxelGrid) -> None:
    """Populate every floor and wing of the Volkswagen Wolfsburg Plant with walkable interiors."""
    build_west_exhibition_and_dorms(g)
    build_central_canteen_lounge_gym_boardroom(g)
    build_turbine_control_east_and_assembly(g)
