# The Wreath of the Underground

A vanilla **Minecraft Java Edition datapack + resource pack** implementing the relic shown in the supplied reference. I chose a datapack instead of a loader mod: the gameplay runs server-side, so the same world can move from singleplayer to a vanilla multiplayer server without installing Fabric/Forge/NeoForge. The matching resource pack supplies the custom 3D item and animated crystals.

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

## Install in singleplayer

1. Extract the bundle ZIP. It contains `datapack/` and `resourcepack/` folders (each with `pack.mcmeta` at its root) plus ready-to-install ZIPs for both packs.
2. In Minecraft, open the target world's **Edit** screen and choose **Open World Folder**. Copy the `datapack/` folder into that world's `datapacks` folder (or place the datapack ZIP there, left zipped).
3. Copy the `resourcepack/` folder into `.minecraft/resourcepacks` (or place the resource-pack ZIP there), then enable it under **Options → Resource Packs**.
4. Load/reload the world. Run `/reload` if it was already open.
5. For a quick test, run `/function wreath:give` in chat. Check charge/cooldown with `/function wreath:status`.
6. In normal survival, craft it with the recipe above after the Echo Shard unlock.

The datapack still provides the gameplay if the resource pack is disabled, but the item will look like its vanilla carrot-on-a-stick base item.

## Move the world to multiplayer

- Install the datapack ZIP in the **server world's** `datapacks` folder and run `/reload` (or restart).
- Give every player the resource pack, or host it and configure the server resource-pack download in `server.properties`.
- The gameplay, energy, cooldowns, combat fade and mob effects are per-player/server-side. Clients need the resource pack only for the custom appearance and animated texture.

## Art and rebuild

- `packs/wreath/resourcepack/assets/wreath/models/item/underground_wreath.json` is the custom 3D Java item model. It is normal model JSON and can be opened/continued in Blockbench.
- Hand-built pixel textures include animated amethyst and soul crystals, a skull clasp, chain/iron detailing, and pack icons. The crystal textures pulse in-game; vanilla item models do not support bone/skeletal animation, so the pack uses animated textures and cast particles instead of requiring an Animated Java plugin or client mod.
- `scripts/generate_art.py` regenerates the model, textures and icons using only Python's standard library.
- `scripts/validate_pack.py` checks required datapack/resource-pack folders, JSON, function references, recipe/model links, texture dimensions and scoreboard-name limits.
- `python scripts/build_packs.py` validates and creates install ZIPs plus `deliverables/Wreath_Of_The_Underground_Java_26.3/{datapack,resourcepack}/`.

## Known vanilla limitation

Minecraft's Invisibility effect hides the player model, but vanilla still renders worn armor and held items. This is normal potion behavior; hiding those would require a client-side mod or additional equipment handling, which would make the future-server setup less universal.

The pack has passed static validation. It has **not** been launched inside a Minecraft client/server in this workspace, so a final in-game smoke test on Java 26.3 is still recommended.
