"""Sparse 3D voxel grid and architectural geometry primitives for Minecraft structures."""

from __future__ import annotations

import math
import os
from typing import Callable, Dict, Iterable, List, Optional, Tuple, Union

from .nbt_io import DEFAULT_DATA_VERSION, write_structure_nbt

BlockSpec = Union[str, Tuple[str, Optional[Dict[str, str]]], Callable[[int, int, int], Union[str, Tuple[str, Optional[Dict[str, str]]]]]]
PropsTuple = Tuple[Tuple[str, str], ...]
CellValue = Tuple[str, PropsTuple]


def _normalize_props(props: Optional[Dict[str, str]]) -> PropsTuple:
    if not props:
        return ()
    return tuple(sorted((str(k), str(v)) for k, v in props.items()))


def _resolve_block(
    spec: BlockSpec,
    x: int,
    y: int,
    z: int,
    default_props: Optional[Dict[str, str]] = None,
) -> Tuple[str, PropsTuple]:
    res = spec(x, y, z) if callable(spec) else spec
    if isinstance(res, tuple):
        name, p = res
        return str(name), _normalize_props(p if p is not None else default_props)
    return str(res), _normalize_props(default_props)


class VoxelGrid:
    """Sparse 3D voxel canvas with architectural primitives and NBT export."""

    def __init__(self, width: int, height: int, depth: int) -> None:
        self.width = int(width)
        self.height = int(height)
        self.depth = int(depth)
        self.cells: Dict[Tuple[int, int, int], CellValue] = {}

    def in_bounds(self, x: int, y: int, z: int) -> bool:
        return 0 <= x < self.width and 0 <= y < self.height and 0 <= z < self.depth

    def set(
        self,
        x: int,
        y: int,
        z: int,
        block: Union[str, Tuple[str, Optional[Dict[str, str]]]],
        props: Optional[Dict[str, str]] = None,
    ) -> None:
        ix, iy, iz = int(x), int(y), int(z)
        if not self.in_bounds(ix, iy, iz):
            return
        if isinstance(block, tuple):
            name, p = block
            norm_props = _normalize_props(p if p is not None else props)
        else:
            name = str(block)
            norm_props = _normalize_props(props)
        if name == "minecraft:air":
            self.cells.pop((ix, iy, iz), None)
        else:
            self.cells[(ix, iy, iz)] = (name, norm_props)

    def get(self, x: int, y: int, z: int) -> Optional[CellValue]:
        return self.cells.get((int(x), int(y), int(z)))

    def fill(
        self,
        x1: int,
        y1: int,
        z1: int,
        x2: int,
        y2: int,
        z2: int,
        block: BlockSpec,
        props: Optional[Dict[str, str]] = None,
    ) -> None:
        xa, xb = max(0, min(int(x1), int(x2))), min(self.width - 1, max(int(x1), int(x2)))
        ya, yb = max(0, min(int(y1), int(y2))), min(self.height - 1, max(int(y1), int(y2)))
        za, zb = max(0, min(int(z1), int(z2))), min(self.depth - 1, max(int(z1), int(z2)))
        for x in range(xa, xb + 1):
            for y in range(ya, yb + 1):
                for z in range(za, zb + 1):
                    name, norm_props = _resolve_block(block, x, y, z, props)
                    if name == "minecraft:air":
                        self.cells.pop((x, y, z), None)
                    else:
                        self.cells[(x, y, z)] = (name, norm_props)

    def fill_hollow(
        self,
        x1: int,
        y1: int,
        z1: int,
        x2: int,
        y2: int,
        z2: int,
        block: BlockSpec,
        props: Optional[Dict[str, str]] = None,
        floor: bool = True,
        roof: bool = True,
    ) -> None:
        xa, xb = min(int(x1), int(x2)), max(int(x1), int(x2))
        ya, yb = min(int(y1), int(y2)), max(int(y1), int(y2))
        za, zb = min(int(z1), int(z2)), max(int(z1), int(z2))
        for x in range(max(0, xa), min(self.width - 1, xb) + 1):
            for y in range(max(0, ya), min(self.height - 1, yb) + 1):
                for z in range(max(0, za), min(self.depth - 1, zb) + 1):
                    on_shell = (
                        x == xa
                        or x == xb
                        or z == za
                        or z == zb
                        or (floor and y == ya)
                        or (roof and y == yb)
                    )
                    if on_shell:
                        name, norm_props = _resolve_block(block, x, y, z, props)
                        if name == "minecraft:air":
                            self.cells.pop((x, y, z), None)
                        else:
                            self.cells[(x, y, z)] = (name, norm_props)

    def cylinder(
        self,
        cx: float,
        cz: float,
        y1: int,
        y2: int,
        r_bottom: float,
        r_top: float,
        thickness: float,
        block_fn: BlockSpec,
        hollow: bool = True,
        props: Optional[Dict[str, str]] = None,
    ) -> None:
        ya, yb = min(int(y1), int(y2)), max(int(y1), int(y2))
        span = max(1, yb - ya)
        for y in range(max(0, ya), min(self.height - 1, yb) + 1):
            t = (y - ya) / span if yb > ya else 0.0
            r_out = r_bottom + (r_top - r_bottom) * t
            r_in = max(0.0, r_out - thickness) if hollow else 0.0
            r_out_sq = (r_out + 0.35) ** 2
            r_in_sq = (r_in - 0.15) ** 2 if hollow and r_in > 0 else -1.0
            x_min = max(0, int(math.floor(cx - r_out - 1)))
            x_max = min(self.width - 1, int(math.ceil(cx + r_out + 1)))
            z_min = max(0, int(math.floor(cz - r_out - 1)))
            z_max = min(self.depth - 1, int(math.ceil(cz + r_out + 1)))
            for x in range(x_min, x_max + 1):
                dx = x - cx
                for z in range(z_min, z_max + 1):
                    dz = z - cz
                    d2 = dx * dx + dz * dz
                    if d2 <= r_out_sq and d2 >= r_in_sq:
                        name, norm_props = _resolve_block(block_fn, x, y, z, props)
                        if name == "minecraft:air":
                            self.cells.pop((x, y, z), None)
                        else:
                            self.cells[(x, y, z)] = (name, norm_props)

    def line_box(
        self,
        p1: Tuple[float, float, float],
        p2: Tuple[float, float, float],
        half_w: float,
        half_h: float,
        block_fn: BlockSpec,
        hollow: bool = False,
        props: Optional[Dict[str, str]] = None,
    ) -> None:
        x1, y1, z1 = p1
        x2, y2, z2 = p2
        dx, dy, dz = x2 - x1, y2 - y1, z2 - z1
        length = math.sqrt(dx * dx + dy * dy + dz * dz)
        steps = max(1, int(math.ceil(length * 2.5)))

        # Build horizontal perpendicular vector in XZ plane for width
        horiz_len = math.hypot(dx, dz)
        if horiz_len > 1e-6:
            px, pz = -dz / horiz_len, dx / horiz_len
        else:
            px, pz = 0.0, 1.0

        hw = int(round(half_w))
        hh = int(round(half_h))
        for i in range(steps + 1):
            t = i / steps
            cx = x1 + dx * t
            cy = y1 + dy * t
            cz = z1 + dz * t
            for w_off in range(-hw, hw + 1):
                for h_off in range(-hh, hh + 1):
                    if hollow and abs(w_off) < hw and abs(h_off) < hh:
                        continue
                    vx = int(round(cx + px * w_off))
                    vy = int(round(cy + h_off))
                    vz = int(round(cz + pz * w_off))
                    if self.in_bounds(vx, vy, vz):
                        name, norm_props = _resolve_block(block_fn, vx, vy, vz, props)
                        if name == "minecraft:air":
                            self.cells.pop((vx, vy, vz), None)
                        else:
                            self.cells[(vx, vy, vz)] = (name, norm_props)

    def place_door(
        self,
        x: int,
        y: int,
        z: int,
        block: str = "minecraft:oak_door",
        facing: str = "south",
        hinge: str = "left",
        open_state: bool = False,
    ) -> None:
        """Place a 2-block-tall Minecraft 1.21.1 door (lower + upper)."""
        open_str = "true" if open_state else "false"
        base_props = {
            "facing": facing,
            "hinge": hinge,
            "open": open_str,
            "powered": "false",
        }
        self.set(x, y, z, block, {**base_props, "half": "lower"})
        self.set(x, y + 1, z, block, {**base_props, "half": "upper"})

    def place_bed(
        self,
        x_foot: int,
        y: int,
        z_foot: int,
        block: str = "minecraft:blue_bed",
        facing: str = "north",
    ) -> None:
        """Place a 2-block Minecraft 1.21.1 bed (foot at given pos, head in facing direction)."""
        deltas = {
            "north": (0, -1),
            "south": (0, 1),
            "west": (-1, 0),
            "east": (1, 0),
        }
        if facing not in deltas:
            raise ValueError(f"Invalid bed facing: {facing!r}")
        dx, dz = deltas[facing]
        self.set(x_foot, y, z_foot, block, {"facing": facing, "occupied": "false", "part": "foot"})
        self.set(x_foot + dx, y, z_foot + dz, block, {"facing": facing, "occupied": "false", "part": "head"})

    @staticmethod
    def _is_connectable_solid(cell: Optional[CellValue]) -> bool:
        if cell is None:
            return False
        name = cell[0]
        if name in ("minecraft:air", "minecraft:water"):
            return False
        if name.endswith("_slab") or name.endswith("_stairs") or name == "minecraft:chain":
            return False
        return True

    def auto_connect_bars_and_walls(self) -> None:
        """Compute vanilla 1.21.1 connection states for iron_bars, glass_pane, and *_wall blocks."""
        targets = [
            (pos, cell)
            for pos, cell in self.cells.items()
            if (
                cell[0] == "minecraft:iron_bars"
                or cell[0] == "minecraft:glass_pane"
                or cell[0].endswith("_stained_glass_pane")
                or cell[0].endswith("_wall")
            )
        ]
        dirs = (("north", 0, -1), ("south", 0, 1), ("west", -1, 0), ("east", 1, 0))
        for (x, y, z), (name, existing_props) in targets:
            props_dict = dict(existing_props)
            if (
                name == "minecraft:iron_bars"
                or name == "minecraft:glass_pane"
                or name.endswith("_stained_glass_pane")
            ):
                for dname, dx, dz in dirs:
                    nbr = self.cells.get((x + dx, y, z + dz))
                    connected = self._is_connectable_solid(nbr)
                    props_dict[dname] = "true" if connected else "false"
                props_dict["waterlogged"] = "false"
            else:
                # Vanilla wall blockstate: north/south/east/west in {none, low, tall}, up in {true, false}
                above = self.cells.get((x, y + 1, z))
                has_above = self._is_connectable_solid(above)
                conn_dirs = []
                for dname, dx, dz in dirs:
                    nbr = self.cells.get((x + dx, y, z + dz))
                    if self._is_connectable_solid(nbr):
                        conn_dirs.append(dname)
                        props_dict[dname] = "tall" if has_above else "low"
                    else:
                        props_dict[dname] = "none"
                straight_ns = set(conn_dirs) == {"north", "south"}
                straight_ew = set(conn_dirs) == {"east", "west"}
                props_dict["up"] = "false" if ((straight_ns or straight_ew) and not has_above) else "true"
                props_dict["waterlogged"] = "false"
            self.cells[(x, y, z)] = (name, _normalize_props(props_dict))

    def _build_palette_and_blocks(
        self,
        cell_items: Iterable[Tuple[Tuple[int, int, int], CellValue]],
    ) -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
        palette_index: Dict[CellValue, int] = {}
        palette: List[Dict[str, object]] = []
        blocks: List[Dict[str, object]] = []

        for (x, y, z), cell in sorted(cell_items, key=lambda kv: (kv[0][1], kv[0][2], kv[0][0])):
            idx = palette_index.get(cell)
            if idx is None:
                idx = len(palette)
                palette_index[cell] = idx
                name, props_tuple = cell
                entry: Dict[str, object] = {"Name": name}
                if props_tuple:
                    entry["Properties"] = dict(props_tuple)
                palette.append(entry)
            blocks.append({"pos": [x, y, z], "state": idx})

        return palette, blocks

    def export_nbt(
        self,
        path: str,
        icon_dir: Optional[str] = "icon-exports-x32",
        data_version: int = DEFAULT_DATA_VERSION,
    ) -> Tuple[int, int]:
        """Auto-connect bars/walls and export the full grid as a Structure Block .nbt."""
        self.auto_connect_bars_and_walls()
        palette, blocks = self._build_palette_and_blocks(self.cells.items())
        write_structure_nbt(
            path=path,
            size=(self.width, self.height, self.depth),
            blocks=blocks,
            palette=palette,
            data_version=data_version,
            icon_dir=icon_dir,
        )
        return len(blocks), len(palette)

    def export_48_tiles(
        self,
        out_dir: str,
        base_name: str,
        icon_dir: Optional[str] = "icon-exports-x32",
        data_version: int = DEFAULT_DATA_VERSION,
        tile_size: int = 48,
    ) -> List[Dict[str, object]]:
        """Split the structure into <=48x48x48 tiles for vanilla Structure Blocks."""
        self.auto_connect_bars_and_walls()
        os.makedirs(out_dir, exist_ok=True)

        nx = math.ceil(self.width / tile_size)
        ny = math.ceil(self.height / tile_size)
        nz = math.ceil(self.depth / tile_size)

        buckets: Dict[Tuple[int, int, int], List[Tuple[Tuple[int, int, int], CellValue]]] = {}
        for (x, y, z), cell in self.cells.items():
            ix, iy, iz = x // tile_size, y // tile_size, z // tile_size
            lx, ly, lz = x - ix * tile_size, y - iy * tile_size, z - iz * tile_size
            buckets.setdefault((ix, iy, iz), []).append(((lx, ly, lz), cell))

        manifest: List[Dict[str, object]] = []
        guide_lines = [
            f"Placement Guide for {base_name} (Full size: {self.width} x {self.height} x {self.depth})",
            f"Vanilla Structure Block max tile size: {tile_size}x{tile_size}x{tile_size}",
            "Load each tile at base_origin + (dx, dy, dz) in Structure Block Load mode:",
            "",
        ]

        for ix in range(nx):
            for iy in range(ny):
                for iz in range(nz):
                    items = buckets.get((ix, iy, iz))
                    if not items:
                        continue
                    dx, dy, dz = ix * tile_size, iy * tile_size, iz * tile_size
                    sw = min(tile_size, self.width - dx)
                    sh = min(tile_size, self.height - dy)
                    sd = min(tile_size, self.depth - dz)
                    fname = f"{base_name}_x{ix}_y{iy}_z{iz}.nbt"
                    fpath = os.path.join(out_dir, fname)
                    palette, blocks = self._build_palette_and_blocks(items)
                    write_structure_nbt(
                        path=fpath,
                        size=(sw, sh, sd),
                        blocks=blocks,
                        palette=palette,
                        data_version=data_version,
                        icon_dir=icon_dir,
                    )
                    manifest.append(
                        {
                            "file": fname,
                            "offset": (dx, dy, dz),
                            "size": (sw, sh, sd),
                            "blocks": len(blocks),
                        }
                    )
                    guide_lines.append(
                        f"  {fname:40s} offset=({dx:3d}, {dy:3d}, {dz:3d})  size=({sw:2d}, {sh:2d}, {sd:2d})  blocks={len(blocks)}"
                    )

        with open(os.path.join(out_dir, "placement_guide.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(guide_lines) + "\n")

        return manifest
