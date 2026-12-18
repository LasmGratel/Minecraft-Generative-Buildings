"""Pure-Python Big-Endian Minecraft NBT encoder, decoder, and Structure Block IO."""

from __future__ import annotations

import gzip
import os
import struct
from typing import Any, Dict, Iterable, List, Optional, Set, Tuple

TAG_END = 0
TAG_BYTE = 1
TAG_SHORT = 2
TAG_INT = 3
TAG_LONG = 4
TAG_FLOAT = 5
TAG_DOUBLE = 6
TAG_BYTE_ARRAY = 7
TAG_STRING = 8
TAG_LIST = 9
TAG_COMPOUND = 10
TAG_INT_ARRAY = 11
TAG_LONG_ARRAY = 12

DEFAULT_DATA_VERSION = 3955  # Minecraft Java 1.21.1


class NBTByte:
    """Represents a signed 8-bit NBT Byte tag."""

    tag_id = TAG_BYTE

    def __init__(self, value: int) -> None:
        self.value = int(value)

    def __repr__(self) -> str:
        return f"NBTByte({self.value})"


class NBTShort:
    """Represents a signed 16-bit NBT Short tag."""

    tag_id = TAG_SHORT

    def __init__(self, value: int) -> None:
        self.value = int(value)

    def __repr__(self) -> str:
        return f"NBTShort({self.value})"


class NBTInt:
    """Represents a signed 32-bit NBT Int tag."""

    tag_id = TAG_INT

    def __init__(self, value: int) -> None:
        self.value = int(value)

    def __repr__(self) -> str:
        return f"NBTInt({self.value})"


class NBTLong:
    """Represents a signed 64-bit NBT Long tag."""

    tag_id = TAG_LONG

    def __init__(self, value: int) -> None:
        self.value = int(value)

    def __repr__(self) -> str:
        return f"NBTLong({self.value})"


class NBTFloat:
    """Represents a 32-bit IEEE 754 NBT Float tag."""

    tag_id = TAG_FLOAT

    def __init__(self, value: float) -> None:
        self.value = float(value)

    def __repr__(self) -> str:
        return f"NBTFloat({self.value})"


class NBTDouble:
    """Represents a 64-bit IEEE 754 NBT Double tag."""

    tag_id = TAG_DOUBLE

    def __init__(self, value: float) -> None:
        self.value = float(value)

    def __repr__(self) -> str:
        return f"NBTDouble({self.value})"


class NBTByteArray:
    """Represents an NBT Byte_Array tag."""

    tag_id = TAG_BYTE_ARRAY

    def __init__(self, values: Iterable[int]) -> None:
        self.values = [int(v) for v in values]


class NBTString:
    """Represents a UTF-8 NBT String tag."""

    tag_id = TAG_STRING

    def __init__(self, value: str) -> None:
        self.value = str(value)

    def __repr__(self) -> str:
        return f"NBTString({self.value!r})"


class NBTList:
    """Represents a homogeneous NBT List tag."""

    tag_id = TAG_LIST

    def __init__(self, elem_type: int, items: Optional[List[Any]] = None) -> None:
        self.elem_type = int(elem_type)
        self.items = list(items) if items is not None else []

    def __len__(self) -> int:
        return len(self.items)

    def __iter__(self):
        return iter(self.items)

    def __getitem__(self, idx: int) -> Any:
        return self.items[idx]

    def __repr__(self) -> str:
        return f"NBTList(type={self.elem_type}, len={len(self.items)})"


class NBTCompound(dict):
    """Represents an NBT Compound tag mapping string keys to NBT tag values."""

    tag_id = TAG_COMPOUND


class NBTIntArray:
    """Represents an NBT Int_Array tag."""

    tag_id = TAG_INT_ARRAY

    def __init__(self, values: Iterable[int]) -> None:
        self.values = [int(v) for v in values]


class NBTLongArray:
    """Represents an NBT Long_Array tag."""

    tag_id = TAG_LONG_ARRAY

    def __init__(self, values: Iterable[int]) -> None:
        self.values = [int(v) for v in values]


def _encode_string(buf: bytearray, text: str) -> None:
    raw = text.encode("utf-8")
    buf.extend(struct.pack(">H", len(raw)))
    buf.extend(raw)


def _encode_payload(buf: bytearray, tag: Any) -> None:
    if isinstance(tag, NBTByte):
        buf.extend(struct.pack(">b", tag.value))
    elif isinstance(tag, NBTShort):
        buf.extend(struct.pack(">h", tag.value))
    elif isinstance(tag, NBTInt):
        buf.extend(struct.pack(">i", tag.value))
    elif isinstance(tag, NBTLong):
        buf.extend(struct.pack(">q", tag.value))
    elif isinstance(tag, NBTFloat):
        buf.extend(struct.pack(">f", tag.value))
    elif isinstance(tag, NBTDouble):
        buf.extend(struct.pack(">d", tag.value))
    elif isinstance(tag, NBTByteArray):
        buf.extend(struct.pack(">i", len(tag.values)))
        if tag.values:
            buf.extend(struct.pack(f">{len(tag.values)}b", *tag.values))
    elif isinstance(tag, NBTString):
        _encode_string(buf, tag.value)
    elif isinstance(tag, NBTList):
        elem_type = tag.elem_type if tag.items else (tag.elem_type or TAG_END)
        buf.append(elem_type)
        buf.extend(struct.pack(">i", len(tag.items)))
        for item in tag.items:
            _encode_payload(buf, item)
    elif isinstance(tag, NBTCompound):
        for key, val in tag.items():
            buf.append(val.tag_id)
            _encode_string(buf, key)
            _encode_payload(buf, val)
        buf.append(TAG_END)
    elif isinstance(tag, NBTIntArray):
        buf.extend(struct.pack(">i", len(tag.values)))
        if tag.values:
            buf.extend(struct.pack(f">{len(tag.values)}i", *tag.values))
    elif isinstance(tag, NBTLongArray):
        buf.extend(struct.pack(">i", len(tag.values)))
        if tag.values:
            buf.extend(struct.pack(f">{len(tag.values)}q", *tag.values))
    else:
        raise TypeError(f"Unsupported NBT tag object: {type(tag)!r}")


def write_nbt(path: str, root_compound: NBTCompound, root_name: str = "") -> None:
    """Serialize an NBTCompound as a gzip-compressed Big-Endian .nbt file."""
    parent = os.path.dirname(os.path.abspath(path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    buf = bytearray()
    buf.append(TAG_COMPOUND)
    _encode_string(buf, root_name)
    _encode_payload(buf, root_compound)
    with gzip.open(path, "wb") as f:
        f.write(buf)


class _Reader:
    def __init__(self, data: bytes) -> None:
        self.data = data
        self.pos = 0

    def read_u8(self) -> int:
        val = self.data[self.pos]
        self.pos += 1
        return val

    def read_fmt(self, fmt: str) -> Tuple[Any, ...]:
        sz = struct.calcsize(fmt)
        vals = struct.unpack_from(fmt, self.data, self.pos)
        self.pos += sz
        return vals

    def read_string(self) -> str:
        (length,) = self.read_fmt(">H")
        raw = self.data[self.pos : self.pos + length]
        self.pos += length
        return raw.decode("utf-8")

    def read_payload(self, tag_id: int) -> Any:
        if tag_id == TAG_BYTE:
            return NBTByte(self.read_fmt(">b")[0])
        if tag_id == TAG_SHORT:
            return NBTShort(self.read_fmt(">h")[0])
        if tag_id == TAG_INT:
            return NBTInt(self.read_fmt(">i")[0])
        if tag_id == TAG_LONG:
            return NBTLong(self.read_fmt(">q")[0])
        if tag_id == TAG_FLOAT:
            return NBTFloat(self.read_fmt(">f")[0])
        if tag_id == TAG_DOUBLE:
            return NBTDouble(self.read_fmt(">d")[0])
        if tag_id == TAG_BYTE_ARRAY:
            (n,) = self.read_fmt(">i")
            vals = list(self.read_fmt(f">{n}b")) if n > 0 else []
            return NBTByteArray(vals)
        if tag_id == TAG_STRING:
            return NBTString(self.read_string())
        if tag_id == TAG_LIST:
            elem_type = self.read_u8()
            (n,) = self.read_fmt(">i")
            items = [self.read_payload(elem_type) for _ in range(n)]
            return NBTList(elem_type, items)
        if tag_id == TAG_COMPOUND:
            comp = NBTCompound()
            while True:
                sub_id = self.read_u8()
                if sub_id == TAG_END:
                    break
                name = self.read_string()
                comp[name] = self.read_payload(sub_id)
            return comp
        if tag_id == TAG_INT_ARRAY:
            (n,) = self.read_fmt(">i")
            vals = list(self.read_fmt(f">{n}i")) if n > 0 else []
            return NBTIntArray(vals)
        if tag_id == TAG_LONG_ARRAY:
            (n,) = self.read_fmt(">i")
            vals = list(self.read_fmt(f">{n}q")) if n > 0 else []
            return NBTLongArray(vals)
        raise ValueError(f"Unknown NBT tag id: {tag_id}")


def read_nbt(path: str) -> Tuple[str, NBTCompound]:
    """Read a gzip-compressed (or uncompressed) Big-Endian .nbt file."""
    with open(path, "rb") as raw_f:
        magic = raw_f.read(2)
    if magic == b"\x1f\x8b":
        with gzip.open(path, "rb") as f:
            data = f.read()
    else:
        with open(path, "rb") as f:
            data = f.read()

    reader = _Reader(data)
    root_tag = reader.read_u8()
    if root_tag != TAG_COMPOUND:
        raise ValueError(f"Expected root TAG_COMPOUND (10), got {root_tag}")
    root_name = reader.read_string()
    root_compound = reader.read_payload(TAG_COMPOUND)
    return root_name, root_compound


def load_valid_block_ids(icon_dir: str = "icon-exports-x32") -> Set[str]:
    """Scan exported icon PNG filenames and return valid 'modid:itemid' strings."""
    valid: Set[str] = {"minecraft:air", "minecraft:water"}
    if not os.path.isdir(icon_dir):
        raise FileNotFoundError(f"Icon export directory not found: {icon_dir}")
    for fname in os.listdir(icon_dir):
        if not fname.endswith(".png"):
            continue
        stem = fname[:-4]
        parts = stem.split("__")
        if len(parts) >= 2:
            valid.add(f"{parts[0]}:{parts[1]}")
    return valid


def write_structure_nbt(
    path: str,
    size: Tuple[int, int, int],
    blocks: List[Dict[str, Any]],
    palette: List[Dict[str, Any]],
    data_version: int = DEFAULT_DATA_VERSION,
    icon_dir: Optional[str] = None,
) -> None:
    """Write a Minecraft 1.21.1 Structure Block .nbt file."""
    if icon_dir is not None:
        valid_ids = load_valid_block_ids(icon_dir)
        unknown = [entry["Name"] for entry in palette if entry["Name"] not in valid_ids]
        if unknown:
            raise ValueError(f"Unknown block IDs not in {icon_dir}: {sorted(set(unknown))}")

    palette_nbt_items: List[NBTCompound] = []
    for entry in palette:
        item = NBTCompound()
        item["Name"] = NBTString(entry["Name"])
        props = entry.get("Properties")
        if props:
            props_comp = NBTCompound()
            for k in sorted(props.keys()):
                props_comp[str(k)] = NBTString(str(props[k]))
            item["Properties"] = props_comp
        palette_nbt_items.append(item)

    block_nbt_items: List[NBTCompound] = []
    for b in blocks:
        x, y, z = b["pos"]
        b_comp = NBTCompound()
        b_comp["pos"] = NBTList(TAG_INT, [NBTInt(x), NBTInt(y), NBTInt(z)])
        b_comp["state"] = NBTInt(b["state"])
        block_nbt_items.append(b_comp)

    sx, sy, sz = size
    root = NBTCompound()
    root["DataVersion"] = NBTInt(data_version)
    root["size"] = NBTList(TAG_INT, [NBTInt(sx), NBTInt(sy), NBTInt(sz)])
    root["entities"] = NBTList(TAG_COMPOUND, [])
    root["palette"] = NBTList(TAG_COMPOUND, palette_nbt_items)
    root["blocks"] = NBTList(TAG_COMPOUND, block_nbt_items)

    write_nbt(path, root, root_name="")


def read_structure_nbt(path: str) -> Dict[str, Any]:
    """Read a Structure Block .nbt file into plain Python dicts and lists."""
    _, root = read_nbt(path)
    data_version = root["DataVersion"].value if "DataVersion" in root else None
    size = [v.value for v in root["size"].items]

    palette: List[Dict[str, Any]] = []
    for p in root["palette"].items:
        entry: Dict[str, Any] = {"Name": p["Name"].value}
        if "Properties" in p:
            entry["Properties"] = {k: v.value for k, v in p["Properties"].items()}
        palette.append(entry)

    blocks: List[Dict[str, Any]] = []
    for b in root["blocks"].items:
        pos = [v.value for v in b["pos"].items]
        blocks.append({"pos": pos, "state": b["state"].value})

    return {
        "data_version": data_version,
        "size": size,
        "palette": palette,
        "blocks": blocks,
    }
