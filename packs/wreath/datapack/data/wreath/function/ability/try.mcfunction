execute if score @s wreath_cooldown matches 1.. run title @s actionbar {"text":"The veil is still recharging.","color":"gray"}
execute if score @s wreath_cooldown matches 1.. run playsound minecraft:block.amethyst_block.chime player @s ~ ~ ~ 0.25 0.55

execute unless score @s wreath_cooldown matches 1.. if score @s wreath_energy matches ..29 run title @s actionbar {"text":"Not enough deep charge — mine amethyst or sculk.","color":"dark_aqua"}
execute unless score @s wreath_cooldown matches 1.. if score @s wreath_energy matches ..29 run playsound minecraft:block.amethyst_block.chime player @s ~ ~ ~ 0.25 0.45

execute unless score @s wreath_cooldown matches 1.. if score @s wreath_energy matches 30.. if predicate wreath:bright run function wreath:ability/cast_bright
execute unless score @s wreath_cooldown matches 1.. if score @s wreath_energy matches 30.. unless predicate wreath:bright run function wreath:ability/cast_dark
