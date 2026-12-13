#!/usr/bin/env python3
"""Build the Java packs, an importable singleplayer world ZIP, and a bundle."""
from __future__ import annotations

import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKS = ROOT / "packs" / "wreath"
DIST = ROOT / "deliverables"
DP = PACKS / "datapack"
RP = PACKS / "resourcepack"
VERSION = "26.3"
DP_ZIP = DIST / f"Wreath_Of_The_Underground_Datapack_Java_{VERSION}.zip"
RP_ZIP = DIST / f"Wreath_Of_The_Underground_Resourcepack_Java_{VERSION}.zip"
BUNDLE = DIST / f"Wreath_Of_The_Underground_Bundle_Java_{VERSION}.zip"
WORLD_ZIP = DIST / f"Wreath_Of_The_Underground_World_Java_{VERSION}.zip"
WORLD_ROOT = DIST / f"Wreath_Of_The_Underground_World_Java_{VERSION}"
FOLDER_BUNDLE = DIST / f"Wreath_Of_The_Underground_Java_{VERSION}"


def zip_pack(source: Path, target: Path) -> None:
    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in sorted(source.rglob("*")):
            if path.is_file():
                archive.write(path, path.relative_to(source).as_posix())


def main() -> int:
    DIST.mkdir(parents=True, exist_ok=True)
    subprocess.run([sys.executable, str(ROOT / "scripts" / "generate_art.py")], check=True)
    subprocess.run([sys.executable, str(ROOT / "scripts" / "validate_pack.py")], check=True)
    zip_pack(DP, DP_ZIP)
    zip_pack(RP, RP_ZIP)

    # Also publish a folder-based install layout so the pack.mcmeta/data/assets roots
    # are visible and users can copy each pack folder directly into Minecraft.
    if FOLDER_BUNDLE.exists():
        shutil.rmtree(FOLDER_BUNDLE)
    FOLDER_BUNDLE.mkdir(parents=True)
    shutil.copytree(DP, FOLDER_BUNDLE / "datapack")
    shutil.copytree(RP, FOLDER_BUNDLE / "resourcepack")
    shutil.copy2(ROOT / "README.md", FOLDER_BUNDLE / "README.md")

    subprocess.run([sys.executable, str(ROOT / "scripts" / "build_world.py")], check=True)
    subprocess.run([sys.executable, str(ROOT / "scripts" / "validate_world.py")], check=True)

    # The main bundle includes visible pack folders, separate pack ZIPs, and a world ZIP.
    with zipfile.ZipFile(BUNDLE, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        archive.write(ROOT / "README.md", "README.md")
        archive.write(DP_ZIP, DP_ZIP.name)
        archive.write(RP_ZIP, RP_ZIP.name)
        archive.write(WORLD_ZIP, WORLD_ZIP.name)
        for pack_name, source in (("datapack", DP), ("resourcepack", RP)):
            for path in sorted(source.rglob("*")):
                if path.is_file():
                    archive.write(path, (Path(pack_name) / path.relative_to(source)).as_posix())
    print(
        f"Built:\n  {DP_ZIP.relative_to(ROOT)}\n  {RP_ZIP.relative_to(ROOT)}\n"
        f"  {WORLD_ZIP.relative_to(ROOT)}\n  {BUNDLE.relative_to(ROOT)}\n"
        f"  {FOLDER_BUNDLE.relative_to(ROOT)}\n  {WORLD_ROOT.relative_to(ROOT)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
