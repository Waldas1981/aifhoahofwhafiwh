scoreboard players remove @s wreath_energy 30
scoreboard players set @s wreath_cooldown 500
scoreboard players set @s wreath_active 80
scoreboard players set @s wreath_fade 0

effect give @s minecraft:invisibility 4 0 true
effect give @s minecraft:resistance 4 0 true
effect give @s minecraft:haste 4 0 true
execute at @s run effect give @e[type=#wreath:enemies,distance=..8] minecraft:slowness 4 1 true

execute at @s run particle minecraft:portal ~ ~1 ~ 0.4 0.6 0.4 0.15 28 force
execute at @s run particle minecraft:enchant ~ ~1 ~ 0.45 0.55 0.45 0.8 24 force
execute at @s run playsound minecraft:block.sculk_shrieker.shriek player @a[distance=..24] ~ ~ ~ 0.55 1.3
title @s actionbar {"text":"Veil of the Deep  ·  30 charge","color":"light_purple","italic":true}
