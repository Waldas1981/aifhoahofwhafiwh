#!/usr/bin/env python3
"""Validate the generated Java world archive, its NBT, and embedded packs."""
from __future__ import annotations

import gzip
import json
import struct
import zipfile
from io import BytesIO
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORLD_ZIP = ROOT / "deliverables" / "Wreath_Of_The_Underground_World_Java_26.3.zip"
WORLD_FOLDER = "Wreath_of_the_Underground_26.3"
DATA_VERSION = 5023
errors: list[str] = []


def fail(message: str) -> None:
    errors.append(message)


class Reader:
    def __init__(self, data: bytes):
        self.data = data
        self.pos = 0

    def take(self, size: int) -> bytes:
        if self.pos + size > len(self.data):
            raise ValueError("unexpected end of NBT data")
        result = self.data[self.pos:self.pos + size]
        self.pos += size
        return result

    def unpack(self, fmt: str):
        size = struct.calcsize(fmt)
        return struct.unpack(fmt, self.take(size))[0]

    def string(self) -> str:
        size = self.unpack(">H")
        return self.take(size).decode("utf-8")

    def payload(self, tag_type: int):
        if tag_type == 1:
            return self.unpack(">b")
        if tag_type == 2:
            return self.unpack(">h")
        if tag_type == 3:
            return self.unpack(">i")
        if tag_type == 4:
            return self.unpack(">q")
        if tag_type == 5:
            return self.unpack(">f")
        if tag_type == 6:
            return self.unpack(">d")
        if tag_type == 7:
            length = self.unpack(">i")
            return self.take(length)
        if tag_type == 8:
            return self.string()
        if tag_type == 9:
            element_type = self.unpack(">B")
            length = self.unpack(">i")
            return [self.payload(element_type) for _ in range(length)]
        if tag_type == 10:
            result = {}
            while True:
                child_type = self.unpack(">B")
                if child_type == 0:
                    return result
                name = self.string()
                result[name] = self.payload(child_type)
        if tag_type == 11:
            length = self.unpack(">i")
            return [self.unpack(">i") for _ in range(length)]
        if tag_type == 12:
            length = self.unpack(">i")
            return [self.unpack(">q") for _ in range(length)]
        raise ValueError(f"unsupported NBT tag type {tag_type}")


def read_root(data: bytes) -> dict:
    reader = Reader(data)
    tag_type = reader.unpack(">B")
    if tag_type != 10:
        raise ValueError("NBT root is not a compound")
    reader.string()  # root name
    result = reader.payload(tag_type)
    if reader.pos != len(data):
        raise ValueError("trailing bytes after NBT root")
    return result


def main() -> int:
    if not WORLD_ZIP.is_file():
        fail(f"World ZIP is missing: {WORLD_ZIP.relative_to(ROOT)}")
    else:
        try:
            with zipfile.ZipFile(WORLD_ZIP) as archive:
                if archive.testzip() is not None:
                    fail("World archive has a corrupt ZIP entry.")
                names = set(archive.namelist())
                prefix = WORLD_FOLDER + "/"
                level_path = prefix + "level.dat"
                settings_path = prefix + "data/minecraft/world_gen_settings.dat"
                datapack_path = prefix + "datapacks/wreath_underground_26_3/pack.mcmeta"
                resource_path = prefix + "resourcepacks/resources.zip"
                for required in (level_path, settings_path, datapack_path, resource_path):
                    if required not in names:
                        fail(f"World archive is missing {required}.")

                if not errors:
                    level = read_root(gzip.decompress(archive.read(level_path)))
                    data = level.get("Data", {})
                    if data.get("DataVersion") != DATA_VERSION:
                        fail("World level.dat has the wrong DataVersion.")
                    if data.get("LevelName") != "The Wreath of the Underground":
                        fail("World level.dat has the wrong displayed world name.")
                    if data.get("version_history", [])[-1:] != [DATA_VERSION]:
                        fail("World level.dat version_history is missing the current data version.")
                    enabled = data.get("DataPacks", {}).get("Enabled", [])
                    if "file/wreath_underground_26_3" not in enabled:
                        fail("The world does not have the Wreath datapack enabled in DataPacks.")
                    worldgen = read_root(gzip.decompress(archive.read(settings_path)))
                    if worldgen.get("DataVersion") != DATA_VERSION:
                        fail("World generation settings have the wrong DataVersion.")
                    if set(worldgen.get("dimensions", {})) != {
                        "minecraft:overworld", "minecraft:the_nether", "minecraft:the_end"
                    }:
                        fail("World generation settings are missing a vanilla dimension.")
                    if worldgen.get("generate_structures") != 1:
                        fail("World generation should enable vanilla structures.")

                    datapack_meta = json.loads(archive.read(prefix + "datapacks/wreath_underground_26_3/pack.mcmeta"))
                    if datapack_meta.get("pack", {}).get("min_format") != [121, 0]:
                        fail("Embedded datapack metadata does not target Java 26.3.")
                    resource_bytes = archive.read(resource_path)
                    with zipfile.ZipFile(BytesIO(resource_bytes)) as resource_pack:
                        if resource_pack.testzip() is not None:
                            fail("Embedded resource pack has a corrupt ZIP entry.")
                        resource_meta = json.loads(resource_pack.read("pack.mcmeta"))
                        if resource_meta.get("pack", {}).get("min_format") != [97, 1]:
                            fail("Embedded resource-pack metadata does not target Java 26.3.")
                        if "assets/wreath/models/item/underground_wreath.json" not in resource_pack.namelist():
                            fail("Embedded resource pack is missing the custom model.")
        except Exception as exc:
            fail(f"Could not validate world archive: {exc}")

    if errors:
        print("World validation failed:")
        for error in errors:
            print(f" - {error}")
        return 1
    print("World archive validation passed: ZIP layout, NBT data, datapack activation and embedded resource pack.")
    print("The save has not been opened in a Minecraft 26.3 client in this workspace.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
