#!/usr/bin/env python3
"""Static checks for the datapack and Java resource pack (no Minecraft install needed)."""
from __future__ import annotations

import json
import re
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKS = ROOT / "packs" / "wreath"
DP = PACKS / "datapack"
RP = PACKS / "resourcepack"
errors: list[str] = []


def fail(message: str) -> None:
    errors.append(message)


def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        fail(f"Invalid JSON in {path.relative_to(ROOT)}: {exc}")
        return None


def png_size(path: Path) -> tuple[int, int] | None:
    try:
        data = path.read_bytes()
        if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
            fail(f"Not a PNG: {path.relative_to(ROOT)}")
            return None
        return struct.unpack(">II", data[16:24])
    except OSError as exc:
        fail(f"Cannot read {path.relative_to(ROOT)}: {exc}")
        return None


def validate_json_files() -> None:
    for path in sorted(PACKS.rglob("*")):
        if path.suffix == ".json" or path.name.endswith(".png.mcmeta"):
            load_json(path)


def validate_structure() -> None:
    required = (
        DP / "data",
        DP / "data" / "minecraft" / "tags" / "function",
        DP / "data" / "wreath" / "function",
        DP / "data" / "wreath" / "advancement",
        DP / "data" / "wreath" / "predicate",
        DP / "data" / "wreath" / "recipe",
        DP / "data" / "wreath" / "tags" / "entity_type",
        RP / "assets" / "wreath" / "items",
        RP / "assets" / "wreath" / "models" / "item",
        RP / "assets" / "wreath" / "textures" / "item",
    )
    for path in required:
        if not path.is_dir():
            fail(f"Required Minecraft pack folder is missing: {path.relative_to(ROOT)}")
    for path in (DP / "pack.mcmeta", RP / "pack.mcmeta", DP / "pack.png", RP / "pack.png"):
        if not path.is_file():
            fail(f"Required pack-root file is missing: {path.relative_to(ROOT)}")


def validate_formats() -> None:
    dp_pack = (load_json(DP / "pack.mcmeta") or {}).get("pack", {})
    rp_pack = (load_json(RP / "pack.mcmeta") or {}).get("pack", {})
    if dp_pack.get("min_format") != [121, 0] or dp_pack.get("max_format") != [121, 0]:
        fail("Datapack must target Java 26.3 format [121, 0] with min_format/max_format.")
    if rp_pack.get("min_format") != [97, 1] or rp_pack.get("max_format") != [97, 1]:
        fail("Resource pack must target Java 26.3 format [97, 1] with min_format/max_format.")
    if "pack_format" in dp_pack or "pack_format" in rp_pack:
        fail("Modern 26.3 metadata should use min_format/max_format, not legacy pack_format.")


def validate_functions() -> None:
    function_root = DP / "data"
    for path in sorted(function_root.rglob("*.mcfunction")):
        body = path.read_text(encoding="utf-8")
        for namespace, function in re.findall(r"\bfunction\s+([a-z0-9_.-]+):([a-z0-9_./-]+)", body):
            target = function_root / namespace / "function" / f"{function}.mcfunction"
            if not target.is_file():
                fail(f"Missing function target {namespace}:{function} referenced by {path.relative_to(ROOT)}")
    for path in (DP / "data" / "minecraft" / "tags" / "function").glob("*.json"):
        tag = load_json(path) or {}
        for function_id in tag.get("values", []):
            if ":" not in function_id:
                fail(f"Invalid function tag value {function_id!r} in {path.relative_to(ROOT)}")
                continue
            namespace, function = function_id.split(":", 1)
            target = function_root / namespace / "function" / f"{function}.mcfunction"
            if not target.is_file():
                fail(f"Missing tagged function {function_id} in {path.relative_to(ROOT)}")


def validate_models_and_textures() -> None:
    items_dir = RP / "assets" / "wreath" / "items"
    item_definition = load_json(items_dir / "underground_wreath.json") or {}
    item_model = item_definition.get("model", {}).get("model")
    if item_model != "wreath:item/underground_wreath":
        fail("The item definition should reference wreath:item/underground_wreath.")
    model_path = RP / "assets" / "wreath" / "models" / "item" / "underground_wreath.json"
    model = load_json(model_path) or {}
    textures = model.get("textures", {})
    for key, resource in textures.items():
        if not isinstance(resource, str) or ":" not in resource:
            fail(f"Bad texture reference {key}={resource!r} in the 3D model.")
            continue
        namespace, texture = resource.split(":", 1)
        texture_path = RP / "assets" / namespace / "textures" / f"{texture}.png"
        if not texture_path.is_file():
            fail(f"Missing model texture {resource} ({texture_path.relative_to(ROOT)}).")
    elements = model.get("elements", [])
    if len(elements) < 20:
        fail(f"The relic model looks unexpectedly simple ({len(elements)} elements).")
    allowed_rotations = {-45, -22.5, 0, 22.5, 45}
    for index, element in enumerate(elements):
        start, end = element.get("from", []), element.get("to", [])
        if len(start) != 3 or len(end) != 3:
            fail(f"Model element {index} has invalid from/to coordinates.")
            continue
        if any(not isinstance(v, (int, float)) or v < 0 or v > 16 for v in start + end):
            fail(f"Model element {index} has coordinates outside 0..16.")
        rotation = element.get("rotation")
        if rotation and rotation.get("angle") not in allowed_rotations:
            fail(f"Model element {index} has an unsupported rotation angle.")
        for face in element.get("faces", {}).values():
            ref = face.get("texture", "")
            if not ref.startswith("#") or ref[1:] not in textures:
                fail(f"Model element {index} uses an undefined face texture {ref!r}.")
    for name, expected_size in (("pack.png", (128, 128)),):
        for root in (DP, RP):
            actual = png_size(root / name)
            if actual != expected_size:
                fail(f"{root.relative_to(ROOT)}/{name} should be 128x128, got {actual}.")
    for name, expected_size in (("metal.png", (16, 16)), ("chain.png", (16, 16)), ("skull.png", (16, 16)), ("amethyst.png", (16, 64)), ("soul.png", (16, 64))):
        actual = png_size(RP / "assets" / "wreath" / "textures" / "item" / name)
        if actual != expected_size:
            fail(f"Texture {name} should be {expected_size[0]}x{expected_size[1]}, got {actual}.")


def validate_recipe() -> None:
    recipe = load_json(DP / "data" / "wreath" / "recipe" / "underground_wreath.json") or {}
    pattern = recipe.get("pattern", [])
    key = recipe.get("key", {})
    chars = {char for row in pattern for char in row if char != " "}
    if chars != set(key):
        fail(f"Recipe keys do not match pattern: pattern={sorted(chars)}, keys={sorted(key)}")
    result = recipe.get("result", {})
    if result.get("id") != "minecraft:carrot_on_a_stick":
        fail("Recipe result must use the right-clickable carrot-on-a-stick base item.")
    components = result.get("components") or {}
    if components.get("minecraft:item_model") != "wreath:underground_wreath":
        fail("Recipe result is missing the Wreath item_model component.")
    if not isinstance(components.get("minecraft:custom_name"), dict):
        fail("Recipe result should contain a structured custom_name text component.")
    if not isinstance(components.get("minecraft:lore"), list):
        fail("Recipe result should contain the Wreath lore lines.")


def validate_objective_names() -> None:
    install = DP / "data" / "wreath" / "function" / "install.mcfunction"
    for objective in re.findall(r"^scoreboard objectives add ([a-zA-Z0-9_.+-]+)", install.read_text(encoding="utf-8"), re.MULTILINE):
        if len(objective) > 16:
            fail(f"Scoreboard objective {objective!r} exceeds Minecraft's 16-character limit.")


def main() -> int:
    validate_structure()
    validate_json_files()
    validate_formats()
    validate_functions()
    validate_models_and_textures()
    validate_recipe()
    validate_objective_names()
    if errors:
        print("Pack validation failed:")
        for message in errors:
            print(f" - {message}")
        return 1
    print("Static validation passed: datapack references, JSON, recipe, model, textures and pack formats are consistent.")
    print("Runtime still needs an in-game smoke test on Java 26.3.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
