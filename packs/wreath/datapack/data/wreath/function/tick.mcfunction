# Give each player a private 100-point reserve the first time the pack sees them.
execute as @a unless score @s wreath_init matches 1 run function wreath:player/init

# Mineable underground sources: amethyst clusters restore 20; sculk restores 8.
execute as @a if score @s wreath_ameth > @s wreath_ameth_old run function wreath:energy/amethyst
execute as @a if score @s wreath_sculk > @s wreath_sculk_old run function wreath:energy/sculk

# Cooldowns are per-player and count down in game ticks (500 ticks = 25 seconds).
scoreboard players remove @a[scores={wreath_cooldown=1..}] wreath_cooldown 1

# Small purple portal motes make the four-second veil visible to nearby players.
execute as @a[scores={wreath_active=1}] run title @s actionbar {"text":"The veil dissolves.","color":"dark_purple","italic":true}
execute as @a[scores={wreath_active=1..}] at @s run particle minecraft:portal ~ ~1 ~ 0.28 0.42 0.28 0.015 1 force
scoreboard players remove @a[scores={wreath_active=1..}] wreath_active 1

# Carrot-on-a-stick is the vanilla right-click input. Only marked Wreaths activate.
execute as @a[scores={wreath_used=1..}] at @s if items entity @s weapon.mainhand minecraft:carrot_on_a_stick[minecraft:custom_data~{wreath_of_underground:1}] run function wreath:ability/try
execute as @a[scores={wreath_used=1..}] at @s unless items entity @s weapon.mainhand minecraft:carrot_on_a_stick[minecraft:custom_data~{wreath_of_underground:1}] if items entity @s weapon.offhand minecraft:carrot_on_a_stick[minecraft:custom_data~{wreath_of_underground:1}] run function wreath:ability/try
scoreboard players set @a[scores={wreath_used=1..}] wreath_used 0
