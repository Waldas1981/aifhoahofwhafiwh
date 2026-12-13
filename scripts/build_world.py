#!/usr/bin/env python3
"""Build a fresh Java 26.3 world save with the Wreath datapack and RP embedded."""
from __future__ import annotations

import gzip
import shutil
import struct
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DELIVERABLES = ROOT / "deliverables"
DP = ROOT / "packs" / "wreath" / "datapack"
RP = ROOT / "packs" / "wreath" / "resourcepack"
WORLD_NAME = "Wreath_of_the_Underground_26.3"
WORLD_ROOT = DELIVERABLES / f"Wreath_Of_The_Underground_World_Java_26.3"
WORLD_ZIP = DELIVERABLES / "Wreath_Of_The_Underground_World_Java_26.3.zip"
PACK_FOLDER = "wreath_underground_26_3"
DATA_VERSION = 5023

# Minimal standard-library NBT writer. All names/strings here are ASCII.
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


def nbt_string(value: str) -> bytes:
    raw = value.encode("utf-8")
    if len(raw) > 65535:
        raise ValueError("NBT string exceeds 65535 bytes")
    return struct.pack(">H", len(raw)) + raw


def named(name: str, tag_type: int, payload: bytes) -> bytes:
    return struct.pack(">B", tag_type) + nbt_string(name) + payload


def compound_payload(entries: list[tuple[str, int, bytes]]) -> bytes:
    return b"".join(named(name, tag_type, payload) for name, tag_type, payload in entries) + b"\x00"


def root_compound(entries: list[tuple[str, int, bytes]]) -> bytes:
    return struct.pack(">B", TAG_COMPOUND) + nbt_string("") + compound_payload(entries)


def p_byte(value: int) -> bytes:
    return struct.pack(">b", value)


def p_int(value: int) -> bytes:
    return struct.pack(">i", value)


def p_long(value: int) -> bytes:
    return struct.pack(">q", value)


def p_float(value: float) -> bytes:
    return struct.pack(">f", value)


def p_string(value: str) -> bytes:
    return nbt_string(value)


def p_int_array(values: list[int]) -> bytes:
    return struct.pack(">i", len(values)) + b"".join(p_int(value) for value in values)


def p_list(tag_type: int, values: list[bytes]) -> bytes:
    return struct.pack(">Bi", tag_type, len(values)) + b"".join(values)


def string_list(values: list[str]) -> bytes:
    return p_list(TAG_STRING, [p_string(value) for value in values])


def make_dimension(dimension_type: str, settings: str, biome_type: str, preset: str | None = None) -> bytes:
    biome_entries: list[tuple[str, int, bytes]] = [("type", TAG_STRING, p_string(biome_type))]
    if preset is not None:
        biome_entries.append(("preset", TAG_STRING, p_string(preset)))
    biome_source = compound_payload(biome_entries)
    generator = compound_payload([
        ("type", TAG_STRING, p_string("minecraft:noise")),
        ("settings", TAG_STRING, p_string(settings)),
        ("biome_source", TAG_COMPOUND, biome_source),
    ])
    return compound_payload([
        ("type", TAG_STRING, p_string(dimension_type)),
        ("generator", TAG_COMPOUND, generator),
    ])


def make_world_gen_settings() -> bytes:
    dimensions = compound_payload([
        ("minecraft:overworld", TAG_COMPOUND, make_dimension(
            "minecraft:overworld", "minecraft:overworld", "minecraft:multi_noise", "minecraft:overworld"
        )),
        ("minecraft:the_nether", TAG_COMPOUND, make_dimension(
            "minecraft:the_nether", "minecraft:nether", "minecraft:multi_noise", "minecraft:nether"
        )),
        ("minecraft:the_end", TAG_COMPOUND, make_dimension(
            "minecraft:the_end", "minecraft:end", "minecraft:the_end"
        )),
    ])
    return root_compound([
        ("DataVersion", TAG_INT, p_int(DATA_VERSION)),
        ("seed", TAG_LONG, p_long(2603262603)),
        ("generate_structures", TAG_BYTE, p_byte(1)),
        ("bonus_chest", TAG_BYTE, p_byte(0)),
        ("dimensions", TAG_COMPOUND, dimensions),
    ])


def make_level_dat() -> bytes:
    version = compound_payload([
        ("Id", TAG_INT, p_int(DATA_VERSION)),
        ("Name", TAG_STRING, p_string("26.3")),
        ("Series", TAG_STRING, p_string("main")),
        ("Snapshot", TAG_BYTE, p_byte(0)),
    ])
    difficulty = compound_payload([
        ("difficulty", TAG_STRING, p_string("normal")),
        ("hardcore", TAG_BYTE, p_byte(0)),
        ("locked", TAG_BYTE, p_byte(0)),
    ])
    data_packs = compound_payload([
        ("Enabled", TAG_LIST, string_list(["vanilla", f"file/{PACK_FOLDER}"])),
        ("Disabled", TAG_LIST, string_list([])),
    ])
    spawn = compound_payload([
        ("dimension", TAG_STRING, p_string("minecraft:overworld")),
        ("pos", TAG_INT_ARRAY, p_int_array([0, 80, 0])),
        ("angle", TAG_FLOAT, p_float(0.0)),
    ])
    data = compound_payload([
        ("DataVersion", TAG_INT, p_int(DATA_VERSION)),
        ("Version", TAG_COMPOUND, version),
        ("version_history", TAG_LIST, p_list(TAG_INT, [p_int(DATA_VERSION)])),
        ("LevelName", TAG_STRING, p_string("The Wreath of the Underground")),
        ("GameType", TAG_INT, p_int(0)),
        ("allowCommands", TAG_BYTE, p_byte(1)),
        ("initialized", TAG_BYTE, p_byte(1)),
        ("LastPlayed", TAG_LONG, p_long(int(time.time() * 1000))),
        ("version", TAG_INT, p_int(19133)),
        ("WasModded", TAG_BYTE, p_byte(0)),
        ("difficulty_settings", TAG_COMPOUND, difficulty),
        ("DataPacks", TAG_COMPOUND, data_packs),
        ("spawn", TAG_COMPOUND, spawn),
    ])
    return root_compound([("Data", TAG_COMPOUND, data)])


def zip_pack(source: Path, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in sorted(source.rglob("*")):
            if path.is_file():
                archive.write(path, path.relative_to(source).as_posix())


def main() -> int:
    DELIVERABLES.mkdir(parents=True, exist_ok=True)
    if WORLD_ROOT.exists():
        shutil.rmtree(WORLD_ROOT)
    WORLD_ROOT.mkdir(parents=True)

    # The datapack is a world-local folder; the enabled-pack list in level.dat names it.
    shutil.copytree(DP, WORLD_ROOT / "datapacks" / PACK_FOLDER)
    # Java 26.1+ looks for the bundled singleplayer world pack at resourcepacks/resources.zip.
    zip_pack(RP, WORLD_ROOT / "resourcepacks" / "resources.zip")
    worldgen_path = WORLD_ROOT / "data" / "minecraft" / "world_gen_settings.dat"
    worldgen_path.parent.mkdir(parents=True, exist_ok=True)
    worldgen_path.write_bytes(gzip.compress(make_world_gen_settings(), mtime=0))
    (WORLD_ROOT / "level.dat").write_bytes(gzip.compress(make_level_dat(), mtime=0))
    (WORLD_ROOT / "README.txt").write_text(
        "Fresh Minecraft Java Edition 26.3 survival starter world.\n"
        "The Wreath datapack is installed and enabled. Its resource pack is bundled at\n"
        "resourcepacks/resources.zip and is applied by the client in singleplayer.\n\n"
        "Extract this world folder into .minecraft/saves, then open it in Java 26.3.\n"
        "Cheats are enabled for testing; use /function wreath:give to get the Wreath.\n"
        "This is a new starter world, not a merge into an existing save.\n"
        "On a multiplayer server, the embedded resource pack is not distributed to clients;\n"
        "configure a server resource-pack download if players need the custom model.\n",
        encoding="utf-8",
    )

    if WORLD_ZIP.exists():
        WORLD_ZIP.unlink()
    with zipfile.ZipFile(WORLD_ZIP, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in sorted(WORLD_ROOT.rglob("*")):
            if path.is_file():
                archive.write(path, (Path(WORLD_NAME) / path.relative_to(WORLD_ROOT)).as_posix())
    print(f"Built Java 26.3 world folder and archive:\n  {WORLD_ROOT.relative_to(ROOT)}\n  {WORLD_ZIP.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
