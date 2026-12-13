# The Wreath of the Underground

A vanilla **Minecraft Java Edition world save** with the Wreath datapack already enabled and its resource pack embedded. I chose a datapack instead of a loader mod: the gameplay runs server-side, so this starter world can move to a vanilla multiplayer server without installing Fabric/Forge/NeoForge. The bundled world resource pack supplies the custom 3D item and animated crystals in singleplayer.

## Target

- **Minecraft Java Edition 26.3**
- Datapack format **[121, 0]**; resource-pack format **[97, 1]**
- Metadata uses `min_format`/`max_format`, as required for modern pack formats.
- No mods or plugins required. This is **not a Bedrock pack**.

The target is explicit because Java's custom item-model format, data schemas and pack formats vary by game version. If your launcher shows a different version, tell me before using it; the pack may need a version conversion.

## What is in the pack

### Veil of the Deep
Right-click the Wreath to activate its ability:

- Costs **30** of the player's **100** deep-charge points.
- **25-second** per-player cooldown.
- In dim local light (light level 0–7): **4 seconds** of Invisibility, Resistance I and Haste I; hostile mobs within 8 blocks receive Slowness II.
- In brighter local light (8+): the same effects last **3 seconds** (25% shorter).
- Hitting an entity or taking damage breaks the invisibility. Resistance/Haste and the applied mob slow continue for their original duration.
- Nearby players are deliberately excluded from the slow effect, which avoids unwanted PvP griefing on a future server.
- Purple portal/enchantment particles and a short sculk sound give the cast its visual/audio cue.

The light check uses Minecraft's local light predicate; it does not try to infer whether a place is outdoors from the sky alone.

### Deep charge
- A new player starts with **100** charge when the datapack first initializes them.
- Mine an **amethyst cluster** for **+20** charge or a **sculk block** for **+8**.
- Charge is capped at 100 and does not passively regenerate, so the relic has an actual underground resource loop.

### Crafting
The recipe unlocks when a player obtains an Echo Shard. It uses:

- 4 Amethyst Shards (corners)
- 1 Echo Shard (top-middle)
- 2 Chains (middle-left and middle-right)
- 1 Sculk Catalyst (centre)
- 1 Diamond (bottom-middle)

Crafting grid:

```text
Amethyst   Echo Shard   Amethyst
Chain      Catalyst     Chain
Amethyst   Diamond      Amethyst
```

The recipe output is the tagged, named custom item. The give function is available for testing/admin use.

## Use it as a world (singleplayer)

1. Download `deliverables/Wreath_Of_The_Underground_World_Java_26.3.zip` (also inside the bundle ZIP).
2. Extract it into `.minecraft/saves`. The extracted `Wreath_of_the_Underground_26.3` folder should have `level.dat` at its top level.
3. Start **Minecraft Java 26.3** and open **The Wreath of the Underground**. The datapack is enabled in the save, and the custom resource pack is bundled at `resourcepacks/resources.zip` for singleplayer.
4. For a quick test, cheats are enabled: run `/function wreath:give`. Check charge/cooldown with `/function wreath:status`.

This is a **fresh starter world**, not a conversion of or addition to an existing world. It is a Java world ZIP, not a Bedrock `.mcworld` file. To use the item in an existing save instead, put the datapack ZIP in that world's `datapacks` folder and enable the resource-pack ZIP from **Options → Resource Packs**.

## Install the packs into an existing save

The bundle ZIP also contains `datapack/` and `resourcepack/` folders, each with `pack.mcmeta` at its root, plus separate ready-to-install ZIPs. Put the datapack in the target world's `datapacks` folder, put the resource pack in `.minecraft/resourcepacks`, enable it, then run `/reload`.

## Move the world to multiplayer

- Install the datapack ZIP in the **server world's** `datapacks` folder and run `/reload` (or restart).
- The world-embedded `resourcepacks/resources.zip` applies in singleplayer; a dedicated server does not distribute it. Give every player the resource pack, or host it and configure the server resource-pack download in `server.properties`.
- The gameplay, energy, cooldowns, combat fade and mob effects are per-player/server-side. Clients need the resource pack only for the custom appearance and animated texture.

## Art and rebuild

- `packs/wreath/resourcepack/assets/wreath/models/item/underground_wreath.json` is the custom 3D Java item model. It is normal model JSON and can be opened/continued in Blockbench.
- Hand-built pixel textures include animated amethyst and soul crystals, a skull clasp, chain/iron detailing, and pack icons. The crystal textures pulse in-game; vanilla item models do not support bone/skeletal animation, so the pack uses animated textures and cast particles instead of requiring an Animated Java plugin or client mod.
- `scripts/generate_art.py` regenerates the model, textures and icons using only Python's standard library.
- `scripts/validate_pack.py` checks required datapack/resource-pack folders, JSON, function references, recipe/model links, texture dimensions and scoreboard-name limits.
- `python scripts/build_packs.py` validates and creates the world ZIP, pack ZIPs, and folder-based installs under `deliverables/`.

## Known vanilla limitation

Minecraft's Invisibility effect hides the player model, but vanilla still renders worn armor and held items. This is normal potion behavior; hiding those would require a client-side mod or additional equipment handling, which would make the future-server setup less universal.

The pack has passed static validation. It has **not** been launched inside a Minecraft client/server in this workspace, so a final in-game smoke test on Java 26.3 is still recommended.
