"""Fast multi-angle 3D preview renderer reading directly from Structure Block .nbt files."""

from __future__ import annotations

import math
import os
from typing import Dict, List, Optional, Set, Tuple

from PIL import Image, ImageDraw

from .nbt_io import read_structure_nbt


def _build_color_map(icon_dir: str) -> Dict[str, Tuple[int, int, int]]:
    """Extract representative unshaded RGB colors from icon-exports-x32 PNGs."""
    icon_lookup: Dict[str, str] = {}
    if os.path.isdir(icon_dir):
        for fname in sorted(os.listdir(icon_dir)):
            if not fname.endswith(".png"):
                continue
            parts = fname[:-4].split("__")
            if len(parts) >= 2:
                key = f"{parts[0]}:{parts[1]}"
                if key not in icon_lookup:
                    icon_lookup[key] = os.path.join(icon_dir, fname)

    colors: Dict[str, Tuple[int, int, int]] = {
        "minecraft:water": (38, 102, 132),
        "minecraft:air": (220, 232, 245),
    }

    overrides = {
        "minecraft:light_gray_stained_glass": (152, 174, 178),
        "minecraft:white_stained_glass": (196, 214, 222),
        "minecraft:gray_stained_glass": (92, 108, 114),
        "minecraft:tinted_glass": (64, 68, 76),
        "minecraft:sea_lantern": (225, 244, 245),
        "minecraft:ochre_froglight": (245, 226, 175),
        "minecraft:iron_bars": (78, 84, 90),
    }
    colors.update(overrides)

    for block_id, path in icon_lookup.items():
        if block_id in colors:
            continue
        try:
            with Image.open(path) as im:
                rgba = im.convert("RGBA")
                px = [p[:3] for p in rgba.getdata() if p[3] > 200]
                if not px:
                    colors[block_id] = (140, 140, 140)
                    continue
                px.sort(key=lambda c: 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2], reverse=True)
                top = px[: max(1, len(px) // 4)]
                r = int(sum(c[0] for c in top) / len(top))
                g = int(sum(c[1] for c in top) / len(top))
                b = int(sum(c[2] for c in top) / len(top))
                colors[block_id] = (r, g, b)
        except Exception:
            colors[block_id] = (140, 140, 140)

    return colors


def _shade(rgb: Tuple[int, int, int], factor: float) -> Tuple[int, int, int]:
    return (
        max(0, min(255, int(rgb[0] * factor))),
        max(0, min(255, int(rgb[1] * factor))),
        max(0, min(255, int(rgb[2] * factor))),
    )


def _render_view(
    voxels: List[Tuple[int, int, int, str]],
    occupied: Set[Tuple[int, int, int]],
    size: Tuple[int, int, int],
    color_map: Dict[str, Tuple[int, int, int]],
    yaw_deg: float,
    pitch_deg: float,
    panel_w: int,
    panel_h: int,
    title: str,
) -> Image.Image:
    sx, sy, sz = size
    cx, cy, cz = sx * 0.5, sy * 0.5, sz * 0.5

    yaw = math.radians(yaw_deg)
    pitch = math.radians(pitch_deg)
    cos_y, sin_y = math.cos(yaw), math.sin(yaw)
    cos_p, sin_p = math.cos(pitch), math.sin(pitch)

    # Camera forward/right/up basis vectors
    # World: X=East, Y=Up, Z=South.
    # For yaw=0, camera is at -X looking toward +X (West Elevation);
    # yaw=45, camera is SW looking NE; yaw=135, camera is SE looking NW.
    fwd = (cos_p * cos_y, -sin_p, -cos_p * sin_y)
    right = (sin_y, 0.0, cos_y)
    # Up vector = right x fwd
    up = (
        right[1] * fwd[2] - right[2] * fwd[1],
        right[2] * fwd[0] - right[0] * fwd[2],
        right[0] * fwd[1] - right[1] * fwd[0],
    )

    def proj(x: float, y: float, z: float) -> Tuple[float, float, float]:
        dx, dy, dz = x - cx, y - cy, z - cz
        u = dx * right[0] + dy * right[1] + dz * right[2]
        v = dx * up[0] + dy * up[1] + dz * up[2]
        d = dx * fwd[0] + dy * fwd[1] + dz * fwd[2]
        return u, v, d

    # Compute tight 2D bounding box of structure corners
    corners = [
        (x, y, z)
        for x in (0, sx)
        for y in (0, sy)
        for z in (0, sz)
    ]
    us = [proj(*c)[0] for c in corners]
    vs = [proj(*c)[1] for c in corners]
    u_min, u_max = min(us), max(us)
    v_min, v_max = min(vs), max(vs)

    margin_x = 36
    margin_top = 42
    margin_bot = 22
    scale = min(
        (panel_w - 2 * margin_x) / max(1e-5, u_max - u_min),
        (panel_h - margin_top - margin_bot) / max(1e-5, v_max - v_min),
    )
    u_mid = 0.5 * (u_min + u_max)
    v_mid = 0.5 * (v_min + v_max)
    ox = panel_w * 0.5
    oy = margin_top + (panel_h - margin_top - margin_bot) * 0.5

    def to_px(x: float, y: float, z: float) -> Tuple[float, float]:
        u, v, _ = proj(x, y, z)
        return (ox + (u - u_mid) * scale, oy - (v - v_mid) * scale)

    # Determine visible faces per voxel based on camera direction (-fwd points toward camera)
    cam_dir = (-fwd[0], -fwd[1], -fwd[2])
    face_defs = [
        # (normal, neighbor_offset, shade_factor, 4 corner offsets)
        ((0, 1, 0), (0, 1, 0), 1.00, ((0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1))),
        ((0, -1, 0), (0, -1, 0), 0.55, ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1))),
        ((-1, 0, 0), (-1, 0, 0), 0.90, ((0, 0, 0), (0, 1, 0), (0, 1, 1), (0, 0, 1))),
        ((1, 0, 0), (1, 0, 0), 0.72, ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1))),
        ((0, 0, 1), (0, 0, 1), 0.84, ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1))),
        ((0, 0, -1), (0, 0, -1), 0.66, ((0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0))),
    ]

    visible_faces = [
        f for f in face_defs if (f[0][0] * cam_dir[0] + f[0][1] * cam_dir[1] + f[0][2] * cam_dir[2]) > 0.01
    ]

    # Sort surface voxels back-to-front by depth along fwd
    culled: List[Tuple[float, int, int, int, str]] = []
    for x, y, z, name in voxels:
        if all((x + n[0], y + n[1], z + n[2]) in occupied for _, n, _, _ in visible_faces):
            continue
        _, _, d = proj(x + 0.5, y + 0.5, z + 0.5)
        culled.append((d, x, y, z, name))

    culled.sort(key=lambda item: item[0], reverse=True)

    img = Image.new("RGB", (panel_w, panel_h), (218, 230, 242))
    draw = ImageDraw.Draw(img)

    # Sky subtle vertical gradient band at top
    for yy in range(0, panel_h // 2, 4):
        t = yy / (panel_h * 0.5)
        c = (
            int(176 + (218 - 176) * t),
            int(204 + (230 - 204) * t),
            int(232 + (242 - 232) * t),
        )
        draw.rectangle([0, yy, panel_w, yy + 4], fill=c)

    # Precompute projected unit edge offsets in 2D screen space for speed!
    ux, uy = to_px(1, 0, 0)[0] - to_px(0, 0, 0)[0], to_px(1, 0, 0)[1] - to_px(0, 0, 0)[1]
    vx, vy = to_px(0, 1, 0)[0] - to_px(0, 0, 0)[0], to_px(0, 1, 0)[1] - to_px(0, 0, 0)[1]
    wx, wy = to_px(0, 0, 1)[0] - to_px(0, 0, 0)[0], to_px(0, 0, 1)[1] - to_px(0, 0, 0)[1]
    base_px, base_py = to_px(0, 0, 0)

    # Build relative corner offsets per visible face
    fast_faces = []
    for _, n_off, shade_f, corners_4 in visible_faces:
        c_offs = tuple(
            (c[0] * ux + c[1] * vx + c[2] * wx, c[0] * uy + c[1] * vy + c[2] * wy)
            for c in corners_4
        )
        fast_faces.append((n_off, shade_f, c_offs))

    is_ortho = abs(pitch_deg) < 1.0 and abs(yaw_deg) < 1.0

    for _, x, y, z, name in culled:
        bx = base_px + x * ux + y * vx + z * wx
        by = base_py + x * uy + y * vy + z * wy
        base_rgb = color_map.get(name, (140, 140, 140))

        # Subtle height + ambient contrast
        if name == "minecraft:water":
            for n_off, shade_f, c_offs in fast_faces:
                if (x + n_off[0], y + n_off[1], z + n_off[2]) not in occupied:
                    poly = [(bx + dx, by + dy) for dx, dy in c_offs]
                    draw.polygon(poly, fill=_shade(base_rgb, shade_f))
            continue

        for n_off, shade_f, c_offs in fast_faces:
            if (x + n_off[0], y + n_off[1], z + n_off[2]) in occupied:
                continue
            # Slight AO darkening if adjacent to a block above-front
            ao = 1.0
            if n_off != (0, 1, 0) and (x + n_off[0], y + 1, z + n_off[2]) in occupied:
                ao = 0.90
            col = _shade(base_rgb, shade_f * ao)
            poly = [(bx + dx, by + dy) for dx, dy in c_offs]
            if is_ortho:
                xs = [p[0] for p in poly]
                ys = [p[1] for p in poly]
                draw.rectangle([min(xs), min(ys), max(xs), max(ys)], fill=col)
            else:
                draw.polygon(poly, fill=col)

    # Header bar & label
    draw.rectangle([0, 0, panel_w, 28], fill=(32, 38, 46))
    draw.text((12, 8), title, fill=(240, 244, 248))
    draw.rectangle([0, 0, panel_w - 1, panel_h - 1], outline=(90, 100, 112), width=2)
    return img


def render_structure_preview(
    nbt_path: str,
    out_png_path: str,
    icon_dir: str = "icon-exports-x32",
) -> str:
    """Read a Structure Block .nbt file and render a 4-view 1600x1200 preview contact sheet."""
    data = read_structure_nbt(nbt_path)
    sx, sy, sz = data["size"]
    palette = data["palette"]
    blocks = data["blocks"]

    color_map = _build_color_map(icon_dir)
    voxels: List[Tuple[int, int, int, str]] = []
    occupied: Set[Tuple[int, int, int]] = set()
    transparent_names = {
        "minecraft:water",
        "minecraft:light_gray_stained_glass",
        "minecraft:white_stained_glass",
        "minecraft:gray_stained_glass",
        "minecraft:tinted_glass",
        "minecraft:iron_bars",
    }

    for b in blocks:
        x, y, z = b["pos"]
        name = palette[b["state"]]["Name"]
        if name == "minecraft:air":
            continue
        voxels.append((x, y, z, name))
        if name not in transparent_names:
            occupied.add((x, y, z))

    panel_w, panel_h = 800, 600
    views = [
        (42.0, 20.0, "1. SW 3/4 Isometric View (Canal Front / VW_Wolfsburg.jpg angle)"),
        (132.0, 22.0, "2. SE 3/4 Isometric View (Cooling Towers & Coal Conveyor)"),
        (0.0, 0.0, "3. West Elevation (VW Emblem & Auxiliary Twin Stacks)"),
        (48.0, 38.0, "4. Aerial SW-Top 3/4 View (Sawtooth Roofs & 4 Chimneys)"),
    ]

    canvas = Image.new("RGB", (panel_w * 2, panel_h * 2), (25, 30, 36))
    for idx, (yaw, pitch, title) in enumerate(views):
        panel = _render_view(
            voxels=voxels,
            occupied=occupied,
            size=(sx, sy, sz),
            color_map=color_map,
            yaw_deg=yaw,
            pitch_deg=pitch,
            panel_w=panel_w,
            panel_h=panel_h,
            title=title,
        )
        px = (idx % 2) * panel_w
        py = (idx // 2) * panel_h
        canvas.paste(panel, (px, py))

    out_dir = os.path.dirname(os.path.abspath(out_png_path))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    canvas.save(out_png_path)
    return out_png_path


def render_interior_cutaways(
    nbt_path: str,
    out_png_path: str,
    slices: List[Tuple[int, int, str]],
    icon_dir: str = "icon-exports-x32",
) -> str:
    """Render up to 4 horizontal floor-slice cutaway plans directly from an .nbt file."""
    data = read_structure_nbt(nbt_path)
    sx, _, sz = data["size"]
    palette = data["palette"]
    blocks = data["blocks"]

    color_map = _build_color_map(icon_dir)
    transparent_names = {
        "minecraft:water",
        "minecraft:light_gray_stained_glass",
        "minecraft:white_stained_glass",
        "minecraft:gray_stained_glass",
        "minecraft:light_blue_stained_glass",
        "minecraft:blue_stained_glass",
        "minecraft:red_stained_glass",
        "minecraft:black_stained_glass",
        "minecraft:tinted_glass",
        "minecraft:glass",
        "minecraft:glass_pane",
        "minecraft:iron_bars",
    }

    parsed_blocks: List[Tuple[int, int, int, str]] = []
    for b in blocks:
        x, y, z = b["pos"]
        name = palette[b["state"]]["Name"]
        if name != "minecraft:air":
            parsed_blocks.append((x, y, z, name))

    panel_w, panel_h = 800, 600
    canvas = Image.new("RGB", (panel_w * 2, panel_h * 2), (25, 30, 36))

    for idx, (y_min, y_max, title) in enumerate(slices[:4]):
        voxels: List[Tuple[int, int, int, str]] = []
        occupied: Set[Tuple[int, int, int]] = set()
        for x, y, z, name in parsed_blocks:
            if y_min <= y <= y_max:
                ly = y - y_min
                voxels.append((x, ly, z, name))
                if name not in transparent_names:
                    occupied.add((x, ly, z))

        slice_h = max(1, y_max - y_min + 1)
        panel = _render_view(
            voxels=voxels,
            occupied=occupied,
            size=(sx, slice_h, sz),
            color_map=color_map,
            yaw_deg=90.0,
            pitch_deg=78.0,
            panel_w=panel_w,
            panel_h=panel_h,
            title=title,
        )
        px = (idx % 2) * panel_w
        py = (idx // 2) * panel_h
        canvas.paste(panel, (px, py))

    out_dir = os.path.dirname(os.path.abspath(out_png_path))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    canvas.save(out_png_path)
    return out_png_path
