"""Generator for the Volkswagen Wolfsburg Plant (Heizkraftwerk Wolfsburg) in Minecraft 1.21.1 .nbt format.

Bounding box: 136 (X: West -> East) x 80 (Y: Up) x 64 (Z: North -> South).
-X = West (illuminated VW emblem facade)
+X = East (coal conveyor bridge & east annex)
-Z = North (rear sawtooth factory halls)
+Z = South (Mittelland Canal waterfront)
"""

from __future__ import annotations

import math
import os
import sys
from typing import Dict, Optional, Tuple

# Ensure repository root is on sys.path when executed directly
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from mc_builder import (
    DEFAULT_DATA_VERSION,
    VoxelGrid,
    render_interior_cutaways,
    render_structure_preview,
)
from generators.volkswagen_wolfsburg_interior import populate_wolfsburg_interior

WIDTH = 136
HEIGHT = 80
DEPTH = 64

# ---------------------------------------------------------------------------
# Deterministic textured material functions
# ---------------------------------------------------------------------------

def _hash3(x: int, y: int, z: int) -> int:
    h = (x * 73856093) ^ (y * 19349663) ^ (z * 83492791)
    h = ((h >> 16) ^ h) * 0x45D9F3B
    h = ((h >> 16) ^ h) * 0x45D9F3B
    return (h >> 16) ^ h


def clinker_brick(x: int, y: int, z: int) -> str:
    """Cohesive dark German clinker brick mix without harsh high-contrast speckling."""
    r = _hash3(x, y, z) % 100
    if r < 68:
        return "yuushya:red_bricks"
    if r < 86:
        return "minecraft:bricks"
    if r < 96:
        return "rechiseled:granite_bricks"
    return "minecraft:brown_terracotta"


def dark_rib_brick(x: int, y: int, z: int) -> str:
    """Darker fluted masonry for vertical recessed ribs and pilasters."""
    return "yuushya:a_brown_vertical_compact"


def chimney_brick(x: int, y: int, z: int) -> str:
    """Weathered warmer terracotta-brown masonry tapering upward with soot-stained crown."""
    if y >= 74:
        if y == 78:
            return "rechiseled:basalt_bricks"
        return "yuushya:red_bricks" if (_hash3(x, y, z) % 100) < 75 else "minecraft:brown_terracotta"
    # Gentle horizontal masonry weathering without harsh dark speckles
    band = (y // 8) % 3
    r = _hash3(x, y, z) % 100
    if band == 0:
        if r < 55:
            return "minecraft:mud_bricks"
        if r < 85:
            return "rechiseled:granite_bricks"
        return "minecraft:terracotta"
    elif band == 1:
        if r < 50:
            return "rechiseled:granite_bricks"
        if r < 85:
            return "minecraft:mud_bricks"
        return "minecraft:bricks"
    else:
        if r < 50:
            return "minecraft:terracotta"
        if r < 85:
            return "minecraft:mud_bricks"
        return "rechiseled:granite_bricks"


def steel_siding(x: int, y: int, z: int) -> str:
    """Clean industrial grey steel cladding."""
    return "rechiseled:iron_block_plated"


def aux_stack_metal(x: int, y: int, z: int) -> str:
    """Uniform light-grey cylindrical auxiliary stack cladding."""
    return "minecraft:light_gray_concrete"


def cooling_tower_white(x: int, y: int, z: int) -> str:
    """White concrete cooling tower shell with subtle lower wear."""
    if y <= 11 and (_hash3(x, y, z) % 100) < 35:
        return "yuushya:white_worn_concrete"
    return "minecraft:white_concrete"


# ---------------------------------------------------------------------------
# Architectural feature helpers
# ---------------------------------------------------------------------------

def build_fluted_wall_south(
    g: VoxelGrid,
    x1: int,
    x2: int,
    y1: int,
    y2: int,
    z_face: int,
    rib_step: int = 2,
) -> None:
    """Add projecting vertical brick flutes along a South-facing facade."""
    for x in range(x1, x2 + 1):
        is_rib = (x - x1) % rib_step == 0
        for y in range(y1, y2 + 1):
            if is_rib:
                g.set(x, y, z_face, clinker_brick(x, y, z_face))
            else:
                g.set(x, y, z_face, "yuushya:a_brown_vertical_compact")


def build_window_shaft(
    g: VoxelGrid,
    x1: int,
    x2: int,
    y1: int,
    y2: int,
    z_glass: int,
    z_back_wall: int,
    spandrel_block: str = "minecraft:cyan_terracotta",
    frame_block: str = "minecraft:tuff_bricks",
    glass_block: str = "minecraft:light_gray_stained_glass",
) -> None:
    """Build a recessed vertical glazed stair/elevator shaft open to the interior stairwell."""
    # Carve outer reveal (z_glass + 1) and keep stairwell view open behind glass
    g.fill(x1, y1, z_back_wall, x2, y2, z_glass + 1, "minecraft:air")
    # Frame edges & subtle interior side-wall sconces
    for y in range(y1, y2 + 1):
        g.set(x1, y, z_glass, frame_block)
        g.set(x2, y, z_glass, frame_block)
        if y % 4 == 1:
            g.set(x1, y, z_glass - 1, "minecraft:sea_lantern")
            g.set(x2, y, z_glass - 1, "minecraft:sea_lantern")

    # Alternating horizontal spandrel bands & twin-pane glass rows
    for y in range(y1, y2 + 1):
        rel_y = y - y1
        for x in range(x1 + 1, x2):
            if rel_y % 3 == 0:
                g.set(x, y, z_glass, spandrel_block)
            elif x == (x1 + x2) // 2 and (x2 - x1) >= 4:
                g.set(x, y, z_glass, frame_block)
            else:
                g.set(x, y, z_glass, glass_block)


def build_vw_emblem(g: VoxelGrid, x_face: int, cz: int, cy: int) -> None:
    """Render a crisp 19x19 circular illuminated VW emblem on the West facade."""
    size = 19
    half = size // 2  # 9

    def dist_seg(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> float:
        vx, vy = bx - ax, by - ay
        wx, wy = px - ax, py - ay
        len2 = vx * vx + vy * vy
        t = 0.0 if len2 == 0 else max(0.0, min(1.0, (wx * vx + wy * vy) / len2))
        cx_, cy_ = ax + t * vx, ay + t * vy
        return math.hypot(px - cx_, py - cy_)

    strokes = [
        # Upper V (cleanly separated above W)
        ((-3.2, 6.2), (-0.4, 1.4)),
        ((3.2, 6.2), (0.4, 1.4)),
        ((-0.4, 1.4), (0.4, 1.4)),
        # Lower W (distinct central peak & outer legs)
        ((-5.5, 4.4), (-2.6, -5.6)),
        ((-2.6, -5.6), (0.0, -0.4)),
        ((0.0, -0.4), (2.6, -5.6)),
        ((2.6, -5.6), (5.5, 4.4)),
    ]

    for dz in range(-half, half + 1):
        for dy in range(-half, half + 1):
            r = math.hypot(dz, dy)
            if r > 9.45:
                continue
            z = cz + dz
            y = cy + dy
            g.set(x_face + 1, y, z, "minecraft:blue_concrete")

            if r > 8.2:
                g.set(x_face, y, z, "yuushya:light_gray_worn_concrete")
                g.set(x_face - 1, y, z, "minecraft:white_concrete")
            elif r >= 7.0:
                g.set(x_face, y, z, "minecraft:white_concrete")
                g.set(x_face - 1, y, z, "minecraft:white_concrete")
            else:
                min_d = min(dist_seg(dz, dy, a[0], a[1], b[0], b[1]) for a, b in strokes)
                if min_d <= 0.56:
                    g.set(x_face, y, z, "minecraft:sea_lantern")
                    g.set(x_face - 1, y, z, "minecraft:white_concrete")
                else:
                    g.set(x_face, y, z, "minecraft:blue_concrete")
                    g.set(x_face - 1, y, z, "minecraft:blue_concrete")


def build_chimney(
    g: VoxelGrid,
    cx: float,
    cz: float,
    y_base: int,
    y_top: int,
    has_green_gallery: bool = True,
) -> None:
    """Build one of the 4 iconic tapered brick power-plant chimneys."""
    g.cylinder(
        cx=cx,
        cz=cz,
        y1=y_base,
        y2=y_top,
        r_bottom=4.3,
        r_top=3.0,
        thickness=1.35,
        block_fn=chimney_brick,
        hollow=True,
    )
    # Dark soot flue lining visible near the top rim
    g.cylinder(
        cx=cx,
        cz=cz,
        y1=y_top - 4,
        y2=y_top - 1,
        r_bottom=2.1,
        r_top=2.0,
        thickness=1.0,
        block_fn="minecraft:air",
        hollow=False,
    )
    # Subtle cornice collar near top
    g.cylinder(
        cx=cx,
        cz=cz,
        y1=y_top - 1,
        y2=y_top - 1,
        r_bottom=3.35,
        r_top=3.35,
        thickness=0.6,
        block_fn="yuushya:red_bricks",
        hollow=True,
    )

    if has_green_gallery:
        # Signature oxidized-copper maintenance gallery ring on Chimneys 1 & 2 (y = 44..46)
        g.cylinder(
            cx=cx,
            cz=cz,
            y1=44,
            y2=44,
            r_bottom=4.9,
            r_top=4.9,
            thickness=1.1,
            block_fn="yuushya:steel_structure",
            hollow=True,
        )
        g.cylinder(
            cx=cx,
            cz=cz,
            y1=45,
            y2=45,
            r_bottom=5.15,
            r_top=5.15,
            thickness=1.2,
            block_fn="rechiseled:waxed_oxidized_copper_block_lines",
            hollow=True,
        )
        g.cylinder(
            cx=cx,
            cz=cz,
            y1=46,
            y2=46,
            r_bottom=5.15,
            r_top=5.15,
            thickness=0.9,
            block_fn="minecraft:waxed_oxidized_cut_copper_slab",
            hollow=True,
            props={"type": "bottom", "waterlogged": "false"},
        )
        # Guardrail ring above gallery
        g.cylinder(
            cx=cx,
            cz=cz,
            y1=47,
            y2=47,
            r_bottom=5.1,
            r_top=5.1,
            thickness=0.65,
            block_fn="minecraft:iron_bars",
            hollow=True,
        )
    else:
        # Chimneys 3 & 4 have thin dark upper steel tension collars around y = 66
        g.cylinder(
            cx=cx,
            cz=cz,
            y1=66,
            y2=66,
            r_bottom=3.35,
            r_top=3.35,
            thickness=0.5,
            block_fn="minecraft:deepslate_tile_slab",
            hollow=True,
            props={"type": "bottom", "waterlogged": "false"},
        )


def build_cooling_tower(g: VoxelGrid, cx: float, cz: float, y_base: int = 10, y_top: int = 16) -> None:
    """Build one of the 4 white flared hyperbolic cooling fan towers."""
    # Podium collar base
    g.cylinder(cx, cz, y_base - 1, y_base - 1, 3.4, 3.4, 1.2, "minecraft:light_gray_concrete", hollow=True)
    for y in range(y_base, y_top + 1):
        t = (y - y_base) / max(1, y_top - y_base)
        # Hyperbolic curve: wide bottom (3.2), pinched waist (2.75) around t=0.55, flared rim (3.15)
        r = 2.75 + 0.45 * ((t - 0.55) / 0.55) ** 2
        g.cylinder(cx, cz, y, y, r, r, 1.0, cooling_tower_white, hollow=True)
    # Dark fan pit & internal steel cross-blades
    g.cylinder(cx, cz, y_base, y_base + 1, 2.0, 2.0, 2.0, "minecraft:deepslate_tiles", hollow=False)
    for dx in range(-2, 3):
        g.set(int(round(cx)) + dx, y_base + 2, int(round(cz)), "yuushya:steel_structure")
    for dz in range(-2, 3):
        g.set(int(round(cx)), y_base + 2, int(round(cz)) + dz, "yuushya:steel_structure")


# ---------------------------------------------------------------------------
# Main Plant Assembly
# ---------------------------------------------------------------------------

def build_volkswagen_wolfsburg() -> VoxelGrid:
    g = VoxelGrid(WIDTH, HEIGHT, DEPTH)

    # 1. Canal, Quay Wall & Industrial Yard Base (x=0..135, z=0..63, y=0..3)
    # Solid ground platform north of canal
    g.fill(0, 0, 0, WIDTH - 1, 2, 55, "minecraft:stone")
    g.fill(0, 2, 0, WIDTH - 1, 2, 45, "yuushya:reinforced_concrete")
    # Dockside asphalt road / rail apron (z=46..54)
    g.fill(0, 2, 46, WIDTH - 1, 2, 54, "yuushya:asphalt")
    # Concrete quay coping & basalt sheet-pile waterfront wall
    g.fill(0, 0, 56, WIDTH - 1, 3, 56, "rechiseled:basalt_bricks")
    g.fill(0, 3, 55, WIDTH - 1, 3, 55, "yuushya:reinforced_concrete")
    # Recessed canal mooring bollards / wall coping accents
    for x in range(2, WIDTH, 6):
        g.set(x, 4, 55, "minecraft:deepslate_brick_wall")
    # Waterfront iron safety railing along the West & Central promenade
    g.fill(2, 4, 54, 64, 4, 54, "minecraft:iron_bars")
    # Mittelland Canal bed & water (z=57..63)
    g.fill(0, 0, 57, WIDTH - 1, 0, DEPTH - 1, "rechiseled:basalt_bricks")
    g.fill(0, 1, 57, WIDTH - 1, 2, DEPTH - 1, "minecraft:water", props={"level": "0"})

    # 2. West Emblem Wing & Fluted Buttress Bays (x=4..26, z=22..44, y=3..30)
    # Main West Emblem Hall
    g.fill_hollow(4, 3, 22, 12, 27, 44, clinker_brick)
    # Interior warm floor slabs for depth
    for fy in (9, 15, 21):
        g.fill(5, fy, 23, 11, fy, 43, "yuushya:reinforced_concrete")
    # Vertical fluted ribs on West face (x=4) and South face (z=44)
    for z in range(22, 45, 2):
        g.fill(4, 4, z, 4, 26, z, clinker_brick)
        if z + 1 <= 44:
            g.fill(4, 4, z + 1, 4, 26, z + 1, "yuushya:a_brown_vertical_compact")
    build_fluted_wall_south(g, 4, 12, 4, 26, 44, rib_step=2)
    # Concrete coping rim around top of West block
    g.fill(4, 27, 22, 12, 27, 44, "yuushya:reinforced_concrete")
    # Ground-floor entrance canopy & windows on West/South
    g.fill(6, 7, 45, 11, 7, 45, "minecraft:smooth_stone_slab", props={"type": "top", "waterlogged": "false"})
    g.fill(7, 4, 44, 10, 6, 44, "minecraft:light_gray_stained_glass")
    g.fill(7, 4, 42, 10, 6, 42, "minecraft:ochre_froglight")
    # Small dark vertical slit windows on West face flanking the emblem
    for wz in (25, 41):
        for wy in (7, 13, 19):
            g.fill(4, wy, wz, 4, wy + 2, wz, "minecraft:gray_stained_glass")
            g.set(5, wy + 1, wz, "minecraft:ochre_froglight")
    # Mount the iconic 19x19 Circular VW Emblem on the West facade!
    build_vw_emblem(g, x_face=3, cz=33, cy=17)

    # Two tall projecting vertical fluted brick buttresses (x=13..18, x=20..25)
    for bx1, bx2 in ((13, 18), (20, 25)):
        g.fill_hollow(bx1, 3, 22, bx2, 30, 44, clinker_brick)
        build_fluted_wall_south(g, bx1, bx2, 4, 27, 44, rib_step=2)
        # Signature open vertical attic parapet louver slits (y=27..30)
        for sx in range(bx1 + 1, bx2, 2):
            g.fill(sx, 27, 42, sx, 29, 44, "minecraft:air")
        g.fill(bx1, 30, 22, bx2, 30, 44, clinker_brick)
        g.fill(bx1, 30, 44, bx2, 30, 44, "yuushya:reinforced_concrete")
        # Ground-floor multi-pane industrial windows (y=4..10)
        g.fill(bx1 + 1, 4, 44, bx2 - 1, 5, 44, "minecraft:light_gray_stained_glass")
        g.fill(bx1 + 1, 8, 44, bx2 - 1, 9, 44, "minecraft:light_gray_stained_glass")
        g.fill(bx1 + 1, 4, 42, bx2 - 1, 9, 42, "minecraft:ochre_froglight")

    # Recessed dark slotted window bay between the two buttresses (x=19)
    g.fill_hollow(19, 3, 22, 19, 28, 42, dark_rib_brick)
    for wy in range(6, 26, 4):
        g.fill(19, wy, 42, 19, wy + 1, 42, "minecraft:gray_stained_glass")

    # 3. Tower 1 + Chimney 1 (x=26..39, z=22..46, y=3..33)
    g.fill_hollow(26, 3, 22, 39, 33, 46, clinker_brick)
    g.fill(26, 33, 22, 39, 33, 46, "yuushya:reinforced_concrete")
    # Subtle side corner pilasters
    g.fill(26, 4, 46, 29, 32, 46, clinker_brick)
    g.fill(36, 4, 46, 39, 32, 46, clinker_brick)
    # Recessed full-height vertical window shaft on South face (x=30..35, y=6..29, z=45)
    build_window_shaft(g, x1=30, x2=35, y1=6, y2=29, z_glass=45, z_back_wall=43)
    # Small vertical slit windows on West face of Tower 1 (x=26)
    for wy in range(12, 30, 4):
        g.set(26, wy, 43, "minecraft:gray_stained_glass")
        g.set(26, wy, 40, "minecraft:gray_stained_glass")
    build_chimney(g, cx=32.5, cz=34.0, y_base=33, y_top=78, has_green_gallery=True)

    # 4. Bay 1-2 & Waterfront Brick Annex + Pipe Bridge (x=39..57)
    for bx1, bx2 in ((41, 47), (49, 55)):
        g.fill_hollow(bx1, 3, 22, bx2, 30, 44, clinker_brick)
        build_fluted_wall_south(g, bx1, bx2, 4, 27, 44, rib_step=2)
        for sx in range(bx1 + 1, bx2, 2):
            g.fill(sx, 27, 42, sx, 29, 44, "minecraft:air")
        g.fill(bx1, 30, 44, bx2, 30, 44, "yuushya:reinforced_concrete")
    # Recessed narrow slots at x=40, x=48, x=56
    for sx in (40, 48, 56):
        g.fill_hollow(sx, 3, 22, sx, 28, 42, dark_rib_brick)
        for wy in range(8, 26, 4):
            g.set(sx, wy, 42, "minecraft:gray_stained_glass")

    # Low waterfront brick service annex (x=42..56, z=45..52, y=3..11)
    g.fill_hollow(42, 3, 45, 56, 11, 52, clinker_brick)
    g.fill(42, 11, 45, 56, 11, 52, "yuushya:reinforced_concrete")
    for wx in (44, 46, 51, 53):
        g.fill(wx, 7, 52, wx, 8, 52, "minecraft:light_gray_stained_glass")
        g.set(wx, 7, 50, "minecraft:ochre_froglight")
    # Ground steel roller door
    g.fill(48, 3, 52, 49, 6, 52, "yuushya:a_metal_blindwall_1")

    # Iconic yellow & light-grey industrial pipe gantry in front of Tower 1 (from images.jpg)
    g.fill(28, 8, 48, 42, 8, 48, "minecraft:yellow_concrete")
    g.fill(28, 4, 48, 28, 8, 48, "minecraft:yellow_concrete")
    g.fill(29, 6, 48, 42, 6, 48, "minecraft:light_gray_concrete")
    g.fill(29, 4, 48, 29, 6, 48, "minecraft:light_gray_concrete")
    for px in (31, 36, 41):
        g.fill(px, 3, 47, px, 8, 47, "yuushya:steel_structure")
        g.fill(px, 3, 49, px, 8, 49, "yuushya:steel_structure")

    # 5. Tower 2 + Chimney 2 (x=57..70, z=22..46, y=3..33)
    g.fill_hollow(57, 3, 22, 70, 33, 46, clinker_brick)
    g.fill(57, 33, 22, 70, 33, 46, "yuushya:reinforced_concrete")
    build_window_shaft(g, x1=61, x2=66, y1=7, y2=29, z_glass=45, z_back_wall=43)
    for wy in range(12, 30, 4):
        g.set(57, wy, 43, "minecraft:gray_stained_glass")
        g.set(70, wy, 43, "minecraft:gray_stained_glass")
    build_chimney(g, cx=63.5, cz=34.0, y_base=33, y_top=78, has_green_gallery=True)

    # 6. Central Turbine Hall Gap, Steel Waterfront Shed & Skybridge (x=70..92)
    # Narrow fluted brick wing beside Tower 2
    g.fill_hollow(71, 3, 22, 75, 29, 41, clinker_brick)
    build_fluted_wall_south(g, 71, 75, 4, 27, 41, rib_step=2)

    # Recessed glass curtain-wall boiler hall (x=75..91, z=20..34, y=3..30)
    g.fill_hollow(75, 3, 20, 91, 29, 34, "minecraft:gray_concrete")
    for x in range(76, 91):
        for y in range(6, 28):
            if x % 3 == 0 or y % 4 == 0:
                g.set(x, y, 34, "yuushya:steel_structure")
            else:
                g.set(x, y, 34, "minecraft:light_gray_stained_glass")
            if y % 6 == 2 and x % 4 == 2:
                g.set(x, y, 32, "minecraft:sea_lantern")
    # Protruding white sawtooth skylight roof bays visible in the central gap (y=29..33)
    for sx in range(75, 90, 5):
        for step in range(4):
            g.fill(sx + step, 29 + step, 21, sx + step, 29 + step, 33, "minecraft:white_concrete")
        g.fill(sx + 4, 29, 21, sx + 4, 32, 33, "minecraft:light_gray_stained_glass")

    # Waterfront corrugated steel pump/transformer shed (x=66..78, z=46..53, y=3..11)
    g.fill_hollow(66, 3, 46, 78, 11, 53, steel_siding)
    g.fill(66, 11, 46, 78, 11, 53, "rechiseled:iron_block_plated")
    g.fill(68, 3, 53, 71, 7, 53, "minecraft:black_concrete")  # dark garage bay
    g.fill(74, 8, 53, 76, 9, 53, "yuushya:a_metal_blindwall_1")

    # Horizontal steel enclosed skybridge connecting Tower 2 side & Tower 3 (x=74..92, z=37..40, y=18..21)
    g.fill_hollow(74, 18, 37, 92, 21, 40, steel_siding)
    g.fill(75, 19, 40, 91, 20, 40, "yuushya:a_gray_vertical_compact")
    g.fill(74, 17, 37, 92, 17, 40, "yuushya:steel_structure")

    # 7. Four White Cooling Towers on Brick Podium (x=77..113, z=39..50, y=3..16)
    g.fill_hollow(78, 3, 39, 112, 9, 50, clinker_brick)
    g.fill(78, 9, 39, 112, 9, 50, "yuushya:reinforced_concrete")
    # Podium louvers & maintenance doors
    for lx in range(81, 110, 4):
        g.fill(lx, 5, 50, lx + 1, 7, 50, "yuushya:a_metal_blindwall_1")
    for cx_ct in (82.0, 89.0, 98.0, 105.0):
        build_cooling_tower(g, cx=cx_ct, cz=44.5, y_base=10, y_top=16)

    # 8. Tower 3 + Chimney 3 (x=92..104, z=20..40, y=3..33)
    g.fill_hollow(92, 3, 20, 104, 33, 40, clinker_brick)
    g.fill(92, 33, 20, 104, 33, 40, "yuushya:reinforced_concrete")
    build_window_shaft(
        g,
        x1=96,
        x2=100,
        y1=10,
        y2=29,
        z_glass=39,
        z_back_wall=37,
        spandrel_block="minecraft:tuff_bricks",
        frame_block="minecraft:white_concrete",
        glass_block="minecraft:white_stained_glass",
    )
    build_chimney(g, cx=98.0, cz=30.0, y_base=33, y_top=78, has_green_gallery=False)

    # 9. East Hall, Tower 4 + Chimney 4, & East Annex (x=104..133, z=20..40)
    g.fill_hollow(104, 3, 20, 115, 30, 38, clinker_brick)
    g.fill(104, 30, 20, 115, 30, 38, "yuushya:reinforced_concrete")
    for wx in range(106, 114, 2):
        for wy in (16, 20, 24):
            g.fill(wx, wy, 38, wx, wy + 1, 38, "minecraft:gray_stained_glass")
            g.set(wx, wy, 36, "minecraft:ochre_froglight")

    # Tower 4 + Chimney 4
    g.fill_hollow(115, 3, 20, 126, 33, 40, clinker_brick)
    g.fill(115, 33, 20, 126, 33, 40, "yuushya:reinforced_concrete")
    build_window_shaft(
        g,
        x1=119,
        x2=122,
        y1=10,
        y2=28,
        z_glass=39,
        z_back_wall=37,
        spandrel_block="minecraft:tuff_bricks",
        frame_block="minecraft:white_concrete",
        glass_block="minecraft:white_stained_glass",
    )
    build_chimney(g, cx=120.5, cz=30.0, y_base=33, y_top=78, has_green_gallery=False)

    # East monolithic end annex (x=126..133, z=22..38, y=3..25)
    g.fill_hollow(126, 3, 22, 133, 25, 38, clinker_brick)
    build_fluted_wall_south(g, 126, 133, 4, 24, 38, rib_step=2)
    g.fill(126, 25, 22, 133, 25, 38, "yuushya:reinforced_concrete")

    # 10. Iconic V-Shaped Diagonal Enclosed Coal Conveyor Bridge (x=96..126, z=38..54, y=3..25)
    # Coal loading hopper shed at bottom of lower ramp
    g.fill_hollow(92, 3, 50, 98, 7, 54, steel_siding)
    g.fill(93, 3, 51, 97, 5, 53, "minecraft:black_concrete")
    # Open steel truss tower supporting the East transfer house (x=121..126, z=46..51, y=3..16)
    for tx in (121, 126):
        for tz in (46, 51):
            g.fill(tx, 3, tz, tx, 16, tz, "yuushya:steel_structure")
    for ty in (7, 11, 15):
        g.fill(121, ty, 46, 126, ty, 46, "yuushya:steel_structure")
        g.fill(121, ty, 51, 126, ty, 51, "yuushya:steel_structure")
        g.fill(121, ty, 46, 121, ty, 51, "yuushya:steel_structure")
        g.fill(126, ty, 46, 126, ty, 51, "yuushya:steel_structure")
    # Enclosed steel transfer house atop truss tower (y=16..20)
    g.fill_hollow(120, 16, 46, 127, 20, 51, steel_siding)
    g.fill(120, 20, 46, 127, 20, 51, "rechiseled:iron_block_plated")

    # Lower diagonal conveyor ramp: (96, 5, 52) -> (122, 17, 49)
    g.line_box((96.0, 4.0, 52.0), (122.0, 16.0, 49.0), half_w=1.0, half_h=0.0, block_fn="yuushya:steel_structure")
    g.line_box((96.0, 5.5, 52.0), (122.0, 17.5, 49.0), half_w=1.2, half_h=1.2, block_fn=steel_siding, hollow=False)
    # Upper diagonal conveyor ramp reversing up into Tower 3 bunker: (122, 18, 48) -> (102, 24, 39)
    g.line_box((122.0, 17.0, 48.0), (102.0, 23.0, 39.0), half_w=1.0, half_h=0.0, block_fn="yuushya:steel_structure")
    g.line_box((122.0, 18.5, 48.0), (102.0, 24.5, 39.0), half_w=1.2, half_h=1.2, block_fn=steel_siding, hollow=False)

    # Freight coal cars parked along the dock siding under the conveyor (x=104..120, z=52..53)
    for cx_car in (104, 110, 116):
        g.fill(cx_car, 3, 52, cx_car + 4, 3, 53, "minecraft:deepslate_tiles")
        g.fill(cx_car, 4, 52, cx_car + 4, 4, 53, "yuushya:a_red_vertical_compact")
        g.fill(cx_car + 1, 5, 52, cx_car + 3, 5, 53, "minecraft:black_concrete")

    # 11. Rear North Sawtooth Factory Halls & Twin Auxiliary Grey Stacks (z=2..22)
    g.fill_hollow(4, 3, 2, 128, 19, 22, clinker_brick)
    # North exterior wall industrial windows
    for wx in range(8, 125, 6):
        g.fill(wx, 7, 2, wx + 2, 10, 2, "minecraft:light_gray_stained_glass")
        g.fill(wx, 13, 2, wx + 2, 16, 2, "minecraft:light_gray_stained_glass")
    # West side hall extension (matching images (2).jpg)
    g.fill_hollow(1, 3, 10, 4, 14, 28, clinker_brick)
    g.fill(1, 14, 10, 4, 14, 28, "yuushya:reinforced_concrete")
    for wz in range(12, 26, 4):
        g.fill(1, 7, wz, 1, 10, wz + 1, "minecraft:light_gray_stained_glass")

    # 5 repeating sawtooth north-light roof bays across z=3..21 (pitch along Z)
    for sz_base in (3, 7, 11, 15, 19):
        if sz_base + 3 > 21:
            break
        # Dark south-facing sloped roof pitch
        g.fill(5, 20, sz_base, 127, 20, sz_base + 1, "minecraft:deepslate_tiles")
        g.fill(5, 21, sz_base + 1, 127, 21, sz_base + 1, "yuushya:asphalt")
        g.fill(5, 22, sz_base + 2, 127, 22, sz_base + 2, "minecraft:deepslate_tiles")
        # Bright vertical north-light skylight clerestory face
        g.fill(5, 20, sz_base + 3, 127, 22, sz_base + 3, "minecraft:light_gray_stained_glass")
        for rx in range(5, 128, 6):
            g.fill(rx, 20, sz_base + 3, rx, 22, sz_base + 3, "minecraft:white_concrete")

    # Twin light-grey cylindrical auxiliary stacks behind West wing (from gettyimages-2184195377)
    for cx_aux in (16.0, 23.0):
        g.cylinder(
            cx=cx_aux,
            cz=11.0,
            y1=21,
            y2=46,
            r_bottom=2.0,
            r_top=1.85,
            thickness=1.0,
            block_fn=aux_stack_metal,
            hollow=True,
        )
        # Flared top crown & mid steel service collar
        g.cylinder(cx_aux, 11.0, 45, 46, 2.35, 2.35, 0.9, "minecraft:light_gray_concrete", hollow=True)
        g.cylinder(cx_aux, 11.0, 31, 31, 2.6, 2.6, 0.8, "yuushya:steel_structure", hollow=True)

    # Populate all walkable multi-floor interior zones
    populate_wolfsburg_interior(g)

    return g


def main() -> None:
    out_dir = os.path.join(REPO_ROOT, "output")
    os.makedirs(out_dir, exist_ok=True)
    nbt_path = os.path.join(out_dir, "volkswagen_wolfsburg_plant.nbt")
    preview_path = os.path.join(out_dir, "previews", "volkswagen_wolfsburg_preview.png")
    interior_preview_path = os.path.join(out_dir, "previews", "volkswagen_wolfsburg_interiors.png")
    icon_dir = os.path.join(REPO_ROOT, "icon-exports-x32")

    print("Generating Volkswagen Wolfsburg Plant voxel structure (exterior + interiors)...")
    grid = build_volkswagen_wolfsburg()

    print(f"Exporting full structure to {nbt_path} ...")
    block_count, palette_count = grid.export_nbt(nbt_path, icon_dir=icon_dir, data_version=DEFAULT_DATA_VERSION)
    file_kb = os.path.getsize(nbt_path) / 1024.0
    print(f"  -> {block_count:,} blocks, {palette_count} palette states, {file_kb:.1f} KB")

    print(f"Rendering 4-angle exterior preview from .nbt to {preview_path} ...")
    render_structure_preview(nbt_path, preview_path, icon_dir=icon_dir)

    print(f"Rendering 4-floor interior cutaway preview from .nbt to {interior_preview_path} ...")
    slices = [
        (2, 8, "F1 Ground: Lobby/Exhibition, Cafeteria, Turbines & Assembly Line (y=2..8)"),
        (9, 15, "F2 Mezzanine, Employee Lounge/Aquarium, Catwalk & Assembly Hall (y=9..15)"),
        (16, 22, "F3 Dorms 1-4 + Bath/Laundry, Gym/E-Sports, Control Room, Design Studio (y=16..22)"),
        (23, 28, "F4 Dorms 5-8 + Bath/Laundry, Boardroom, Observation & Archive (y=23..28)"),
    ]
    render_interior_cutaways(nbt_path, interior_preview_path, slices=slices, icon_dir=icon_dir)
    print("Done!")


if __name__ == "__main__":
    main()
