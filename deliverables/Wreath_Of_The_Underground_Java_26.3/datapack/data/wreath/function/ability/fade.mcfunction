effect clear @s minecraft:invisibility
scoreboard players set @s wreath_fade 1
scoreboard players set @s wreath_active 0
execute at @s run particle minecraft:ash ~ ~1 ~ 0.25 0.35 0.25 0.02 10 force
execute at @s run playsound minecraft:block.amethyst_block.chime player @s ~ ~ ~ 0.4 0.45
title @s actionbar {"text":"The veil is broken.","color":"gray","italic":true}
