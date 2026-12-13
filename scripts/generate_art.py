#!/usr/bin/env python3
"""Generate the Wreath's tiny pixel-art textures, animated crystals, icons and model.

Uses only the Python standard library so the pack can be rebuilt without Blockbench
or an image-processing dependency. The exported model is ordinary Java item-model JSON
and can be opened/continued in Blockbench.
"""
from __future__ import annotations

import json
import math
import random
import struct
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKS = ROOT / "packs" / "wreath"
RP = PACKS / "resourcepack"
TEXTURES = RP / "assets" / "wreath" / "textures" / "item"
MODEL = RP / "assets" / "wreath" / "models" / "item" / "underground_wreath.json"

RGBA = tuple[int, int, int, int]


def png_chunk(kind: bytes, data: bytes) -> bytes:
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)


def write_png(path: Path, width: int, height: int, pixels: list[list[RGBA]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = bytearray()
    for row in pixels:
        raw.append(0)  # PNG filter: None
        for r, g, b, a in row:
            raw.extend((r, g, b, a))
    header = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    data = b"\x89PNG\r\n\x1a\n" + png_chunk(b"IHDR", header)
    data += png_chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + png_chunk(b"IEND", b"")
    path.write_bytes(data)


def canvas(width: int, height: int, color: RGBA = (0, 0, 0, 0)) -> list[list[RGBA]]:
    return [[color for _ in range(width)] for _ in range(height)]


def pixel(img: list[list[RGBA]], x: int, y: int, color: RGBA) -> None:
    if 0 <= y < len(img) and 0 <= x < len(img[0]):
        img[y][x] = color


def rect(img: list[list[RGBA]], x0: int, y0: int, x1: int, y1: int, color: RGBA) -> None:
    for y in range(y0, y1):
        for x in range(x0, x1):
            pixel(img, x, y, color)


def polygon(img: list[list[RGBA]], points: list[tuple[int, int]], color: RGBA) -> None:
    min_x = max(0, min(x for x, _ in points))
    max_x = min(len(img[0]) - 1, max(x for x, _ in points))
    min_y = max(0, min(y for _, y in points))
    max_y = min(len(img) - 1, max(y for _, y in points))
    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            inside = False
            j = len(points) - 1
            for i, (xi, yi) in enumerate(points):
                xj, yj = points[j]
                if ((yi > y) != (yj > y)) and x < (xj - xi) * (y - yi) / ((yj - yi) or 1) + xi:
                    inside = not inside
                j = i
            if inside:
                pixel(img, x, y, color)


def color(hex_rgb: str, alpha: int = 255) -> RGBA:
    s = hex_rgb.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), alpha)


def make_metal() -> list[list[RGBA]]:
    rng = random.Random(27)
    shades = [color(v) for v in ("17191f", "22252b", "303238", "414146", "55545a", "716d70", "9b9388")]
    img = canvas(16, 16)
    for y in range(16):
        for x in range(16):
            band = 1 if y in (0, 15) or x in (0, 15) else 0
            idx = 1 + ((x * 3 + y * 2) % 3)
            if (x + 2 * y) % 11 == 0:
                idx = 4
            if rng.random() < 0.08:
                idx = rng.choice((0, 3, 4, 5))
            if band:
                idx = 0 if (x + y) % 2 else 3
            img[y][x] = shades[idx]
    # Hammered seams and iron rivets.
    for y in (4, 11):
        for x in range(1, 15):
            pixel(img, x, y, shades[0] if x % 4 else shades[5])
    for x, y in ((2, 2), (13, 2), (2, 13), (13, 13), (7, 7)):
        pixel(img, x, y, shades[6])
        pixel(img, x + 1, y, shades[2])
    return img


def make_chain() -> list[list[RGBA]]:
    img = canvas(16, 16)
    dark, mid, light, glint = map(color, ("191a20", "45454a", "77757a", "b3aa9b"))
    for y in range(16):
        for x in range(16):
            # Small interlocking links, deliberately chunky at Minecraft scale.
            dx = (x - 3) % 8
            dy = (y - 3) % 8
            ring = (dx in (1, 2, 5, 6) and dy in (0, 7)) or (dy in (1, 2, 5, 6) and dx in (0, 7))
            offset_dx = (x - 7) % 8
            offset_dy = (y - 7) % 8
            second = (offset_dx in (1, 2, 5, 6) and offset_dy in (0, 7)) or (offset_dy in (1, 2, 5, 6) and offset_dx in (0, 7))
            if ring:
                img[y][x] = light if (x + y) % 3 == 0 else mid
            elif second:
                img[y][x] = glint if (x + y) % 5 == 0 else mid
            else:
                img[y][x] = dark
    return img


def crystal_frame(kind: str, phase: int) -> list[list[RGBA]]:
    img = canvas(16, 16)
    pulse = (0, 1, 2, 1)[phase % 4]
    if kind == "amethyst":
        outer = [color(v) for v in ("4f276e", "61317f", "754093", "61317f")][phase % 4]
        left = [color(v) for v in ("a66cce", "c080e8", "d69aff", "c080e8")][phase % 4]
        right = [color(v) for v in ("311845", "49245c", "5c2c70", "49245c")][phase % 4]
        core = [color(v) for v in ("d5a3ff", "e2baff", "f3d2ff", "e2baff")][phase % 4]
        polygon(img, [(8, 0), (14, 7), (12, 13), (8, 15), (3, 10), (2, 6)], outer)
        polygon(img, [(8, 1), (8, 14), (4, 9), (3, 6)], left)
        polygon(img, [(8, 1), (13, 7), (11, 12), (8, 14)], right)
        for x, y in ((6, 3), (7, 2), (8, 2), (5, 5)):
            pixel(img, x, y, core)
        pixel(img, 9, 7, left)
        pixel(img, 8, 9, core if pulse else left)
        pixel(img, 10, 10, outer)
    else:
        outer = [color(v) for v in ("15565c", "1c6870", "23818a", "1c6870")][phase % 4]
        left = [color(v) for v in ("58d9c7", "73f1dc", "9cffe9", "73f1dc")][phase % 4]
        right = [color(v) for v in ("12404a", "15525d", "1b6970", "15525d")][phase % 4]
        core = [color(v) for v in ("b5fff1", "d0fff8", "f1fffd", "d0fff8")][phase % 4]
        polygon(img, [(8, 2), (12, 7), (11, 12), (8, 14), (4, 11), (3, 7)], outer)
        polygon(img, [(8, 2), (8, 13), (4, 10), (4, 7)], left)
        polygon(img, [(8, 2), (11, 7), (10, 11), (8, 13)], right)
        pixel(img, 6, 5, core)
        pixel(img, 7, 4, core)
        pixel(img, 8, 4, core)
        pixel(img, 8, 8, core if pulse else left)
    return img


def make_skull() -> list[list[RGBA]]:
    img = canvas(16, 16)
    outline = color("171a1d")
    bone = color("b7b4a9")
    light = color("e1dacc")
    shade = color("777c7a")
    deep = color("10161a")
    teal = color("36d6c2")
    teal_dark = color("177c78")
    # Square-cut, Minecraft-like skull silhouette.
    rect(img, 4, 2, 12, 4, outline)
    rect(img, 3, 3, 13, 10, outline)
    rect(img, 4, 10, 12, 13, outline)
    rect(img, 5, 13, 11, 15, outline)
    rect(img, 4, 3, 12, 9, bone)
    rect(img, 5, 2, 11, 4, light)
    rect(img, 4, 9, 12, 12, bone)
    rect(img, 5, 12, 11, 14, shade)
    # Chipped stone highlights.
    for x, y in ((5, 4), (6, 3), (10, 3), (11, 5), (4, 7), (11, 8), (6, 10)):
        pixel(img, x, y, light)
    for x, y in ((3, 5), (12, 4), (3, 8), (12, 9), (5, 14), (10, 14)):
        pixel(img, x, y, shade)
    # Deep sockets with soul-lit eyes.
    rect(img, 4, 6, 7, 9, deep)
    rect(img, 9, 6, 12, 9, deep)
    pixel(img, 5, 6, teal_dark)
    pixel(img, 6, 7, teal)
    pixel(img, 10, 6, teal_dark)
    pixel(img, 11, 7, teal)
    # Nose, jaw slots and squared teeth.
    rect(img, 7, 9, 9, 11, deep)
    for x in (5, 7, 9):
        pixel(img, x, 12, light)
    pixel(img, 6, 13, bone)
    pixel(img, 8, 13, light)
    pixel(img, 10, 13, bone)
    return img


def make_icon() -> list[list[RGBA]]:
    size = 128
    img = canvas(size, size, color("080a10"))
    # Quiet vignette and frame.
    for y in range(size):
        for x in range(size):
            d = math.hypot(x - 64, y - 63)
            if d < 61:
                shade = max(0, 12 - int(d / 8))
                pixel(img, x, y, (8 + shade // 3, 10 + shade // 3, 17 + shade, 255))
    rect(img, 5, 5, 123, 8, color("34323c"))
    rect(img, 5, 120, 123, 123, color("34323c"))
    rect(img, 5, 8, 8, 120, color("34323c"))
    rect(img, 120, 8, 123, 120, color("34323c"))
    cx, cy = 64, 64
    for y in range(18, 112):
        for x in range(18, 112):
            d = math.hypot(x - cx, y - cy)
            if 33 <= d <= 47:
                angle = (math.atan2(y - cy, x - cx) + math.pi) / (2 * math.pi)
                segment = int(angle * 8) % 8
                palette = ("77726f", "56535b", "77726f", "46454b", "878078", "55515a", "76716c", "45434b")
                base = color(palette[segment])
                if int(x + y) % 7 == 0:
                    base = color("a09686")
                if int(x - y) % 11 == 0:
                    base = color("27272e")
                pixel(img, x, y, base)
            elif 29 <= d < 33:
                pixel(img, x, y, color("171920"))
    # Eight rivets around the metal circlet.
    for x, y in ((64, 20), (95, 33), (108, 64), (95, 95), (64, 108), (33, 95), (20, 64), (33, 33)):
        rect(img, x - 2, y - 2, x + 2, y + 2, color("b1a79a"))
        pixel(img, x - 1, y - 1, color("d5cbbc"))
    # Amethyst shards, left and right.
    for points in (
        [(24, 51), (31, 34), (37, 51), (34, 66)],
        [(29, 69), (39, 54), (43, 72), (38, 82)],
        [(104, 51), (97, 34), (91, 51), (94, 66)],
        [(99, 69), (89, 54), (85, 72), (90, 82)],
        [(51, 25), (58, 16), (62, 28), (57, 35)],
        [(77, 25), (70, 16), (66, 28), (71, 35)],
    ):
        polygon(img, points, color("69368b"))
        polygon(img, [points[0], points[1], ((points[1][0] + points[2][0]) // 2, (points[1][1] + points[2][1]) // 2), points[3]], color("b576dc"))
        pixel(img, points[1][0], points[1][1] + 2, color("e4b4ff"))
    # Soul gems.
    for x, y in ((48, 41), (80, 41), (31, 73), (97, 73), (64, 28)):
        polygon(img, [(x, y - 5), (x + 4, y), (x, y + 5), (x - 4, y)], color("147c7e"))
        pixel(img, x - 1, y - 2, color("79ffdf"))
        pixel(img, x, y - 1, color("d2fff5"))
    # Small chains on the lower arc.
    for x, y in ((39, 91), (46, 98), (54, 103), (74, 103), (82, 98), (89, 91)):
        rect(img, x - 2, y - 1, x + 2, y + 2, color("292a30"))
        rect(img, x - 1, y, x + 1, y + 1, color("9a9184"))
    # Central skull medallion.
    rect(img, 49, 72, 79, 100, color("24262a"))
    rect(img, 52, 73, 76, 95, color("827e75"))
    rect(img, 54, 74, 74, 93, color("c7c1b4"))
    rect(img, 55, 79, 62, 86, color("12171a"))
    rect(img, 66, 79, 73, 86, color("12171a"))
    rect(img, 57, 80, 60, 83, color("35d7c2"))
    rect(img, 68, 80, 71, 83, color("35d7c2"))
    rect(img, 63, 86, 66, 90, color("15191c"))
    rect(img, 57, 94, 71, 99, color("575954"))
    for x in (59, 63, 67, 71):
        rect(img, x, 94, x + 2, 97, color("d5cebf"))
    return img


def cube(name: str, start: list[float], end: list[float], texture: str, rotation: tuple[float, float, float, float] | None = None) -> dict:
    faces = {
        side: {"uv": [0, 0, 16, 16], "texture": f"#{texture}"}
        for side in ("north", "south", "east", "west", "up", "down")
    }
    element = {"from": start, "to": end, "faces": faces}
    if rotation:
        ox, oy, oz, angle = rotation
        element["rotation"] = {"origin": [ox, oy, oz], "axis": "z", "angle": angle, "rescale": False}
    return element


def make_model() -> dict:
    elements: list[dict] = []
    # Eight dark forged links form a hollow, almost-circular wreath.
    elements.extend([
        cube("upper_keystone", [5.1, 1.3, 6.0], [10.9, 4.1, 10.0], "metal"),
        cube("upper_right_arc", [10.3, 2.7, 6.0], [14.1, 6.1, 10.0], "metal", (12.2, 4.4, 8.0, -45)),
        cube("east_arc", [12.0, 5.0, 6.0], [14.8, 11.0, 10.0], "metal"),
        cube("lower_right_arc", [10.3, 9.9, 6.0], [14.1, 13.3, 10.0], "metal", (12.2, 11.6, 8.0, 45)),
        cube("lower_keystone", [5.1, 11.9, 6.0], [10.9, 14.8, 10.0], "metal"),
        cube("lower_left_arc", [1.9, 9.9, 6.0], [5.7, 13.3, 10.0], "metal", (3.8, 11.6, 8.0, -45)),
        cube("west_arc", [1.2, 5.0, 6.0], [4.0, 11.0, 10.0], "metal"),
        cube("upper_left_arc", [1.9, 2.7, 6.0], [5.7, 6.1, 10.0], "metal", (3.8, 4.4, 8.0, 45)),
    ])
    # Raised front links, rivets and chain tails.
    elements.extend([
        cube("top_chain", [5.0, 3.2, 4.7], [7.4, 4.2, 6.5], "chain"),
        cube("top_chain_right", [8.6, 3.2, 4.7], [11.0, 4.2, 6.5], "chain"),
        cube("west_chain", [2.7, 6.2, 4.8], [4.1, 9.4, 6.4], "chain"),
        cube("east_chain", [11.9, 6.2, 4.8], [13.3, 9.4, 6.4], "chain"),
        cube("lower_chain_left", [3.2, 11.1, 4.5], [4.2, 15.3, 6.0], "chain"),
        cube("lower_chain_right", [11.8, 11.1, 4.5], [12.8, 15.3, 6.0], "chain"),
        cube("keystone_rivet_left", [5.0, 2.3, 4.9], [6.3, 3.4, 6.1], "soul"),
        cube("keystone_rivet_right", [9.7, 2.3, 4.9], [11.0, 3.4, 6.1], "soul"),
    ])
    # Crystalline growths layered in front of the ring. The crystal sheets animate.
    elements.extend([
        cube("amethyst_left_main", [1.6, 4.6, 3.2], [4.8, 8.7, 6.0], "amethyst", (3.2, 6.65, 4.6, -22.5)),
        cube("amethyst_left_spire", [2.4, 2.9, 2.8], [4.2, 7.2, 5.5], "amethyst", (3.3, 5.05, 4.15, 45)),
        cube("amethyst_left_low", [3.4, 7.0, 3.1], [5.4, 9.7, 5.7], "amethyst", (4.4, 8.35, 4.4, 22.5)),
        cube("amethyst_right_main", [11.2, 4.6, 3.2], [14.4, 8.7, 6.0], "amethyst", (12.8, 6.65, 4.6, 22.5)),
        cube("amethyst_right_spire", [11.8, 2.9, 2.8], [13.6, 7.2, 5.5], "amethyst", (12.7, 5.05, 4.15, -45)),
        cube("amethyst_right_low", [10.6, 7.0, 3.1], [12.6, 9.7, 5.7], "amethyst", (11.6, 8.35, 4.4, -22.5)),
        cube("soul_crown", [7.2, 0.8, 3.0], [8.8, 4.5, 5.7], "soul"),
        cube("soul_left", [3.5, 8.0, 3.3], [5.3, 9.4, 5.3], "soul", (4.4, 8.7, 4.3, -22.5)),
        cube("soul_right", [10.7, 8.0, 3.3], [12.5, 9.4, 5.3], "soul", (11.6, 8.7, 4.3, 22.5)),
    ])
    # The skull clasp is the visual focal point at the bottom of the ring.
    elements.extend([
        cube("skull_setting", [4.7, 10.0, 4.5], [11.3, 15.0, 7.2], "metal"),
        cube("soul_skull", [5.1, 10.3, 2.8], [10.9, 14.8, 5.4], "skull"),
        cube("skull_forehead_gem", [7.3, 10.0, 2.6], [8.7, 11.2, 4.3], "soul"),
        cube("lower_rune_left", [5.0, 13.6, 3.6], [6.3, 14.6, 5.2], "soul"),
        cube("lower_rune_right", [9.7, 13.6, 3.6], [11.0, 14.6, 5.2], "soul"),
    ])

    return {
        "credit": "Wreath of the Underground — 3D hand-built relic model",
        "ambientocclusion": True,
        "gui_light": "front",
        "textures": {
            "particle": "wreath:item/metal",
            "metal": "wreath:item/metal",
            "chain": "wreath:item/chain",
            "amethyst": "wreath:item/amethyst",
            "soul": "wreath:item/soul",
            "skull": "wreath:item/skull",
        },
        "elements": elements,
        "display": {
            "gui": {"rotation": [25, 225, 0], "translation": [0, 0, 0], "scale": [0.88, 0.88, 0.88]},
            "ground": {"rotation": [0, 0, 0], "translation": [0, 2, 0], "scale": [0.55, 0.55, 0.55]},
            "fixed": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [0.72, 0.72, 0.72]},
            "thirdperson_righthand": {"rotation": [0, 0, 0], "translation": [0, 2.6, 0.2], "scale": [0.62, 0.62, 0.62]},
            "thirdperson_lefthand": {"rotation": [0, 180, 0], "translation": [0, 2.6, 0.2], "scale": [0.62, 0.62, 0.62]},
            "firstperson_righthand": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [0.76, 0.76, 0.76]},
            "firstperson_lefthand": {"rotation": [0, 180, 0], "translation": [0, 0, 0], "scale": [0.76, 0.76, 0.76]},
        },
    }


def main() -> None:
    TEXTURES.mkdir(parents=True, exist_ok=True)
    write_png(TEXTURES / "metal.png", 16, 16, make_metal())
    write_png(TEXTURES / "chain.png", 16, 16, make_chain())
    write_png(TEXTURES / "skull.png", 16, 16, make_skull())
    for name in ("amethyst", "soul"):
        frames = [crystal_frame(name, i) for i in range(4)]
        stacked = [row[:] for frame in frames for row in frame]
        write_png(TEXTURES / f"{name}.png", 16, 64, stacked)
        (TEXTURES / f"{name}.png.mcmeta").write_text(
            json.dumps({"animation": {"frametime": 5, "frames": [0, 1, 2, 3, 2, 1], "interpolate": True}}, indent=2) + "\n",
            encoding="utf-8",
        )
    MODEL.parent.mkdir(parents=True, exist_ok=True)
    MODEL.write_text(json.dumps(make_model(), indent=2) + "\n", encoding="utf-8")
    icon = make_icon()
    write_png(PACKS / "datapack" / "pack.png", 128, 128, icon)
    write_png(RP / "pack.png", 128, 128, icon)
    print(f"Generated item art, animated crystals, 3D model and pack icons under {PACKS}")


if __name__ == "__main__":
    main()
