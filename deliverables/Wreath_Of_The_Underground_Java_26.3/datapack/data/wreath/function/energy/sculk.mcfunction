scoreboard players operation @s wreath_delta = @s wreath_sculk
scoreboard players operation @s wreath_delta -= @s wreath_sculk_old
scoreboard players operation @s wreath_sculk_old = @s wreath_sculk
scoreboard players operation @s wreath_delta *= #sculk_gain wreath_math
scoreboard players operation @s wreath_energy += @s wreath_delta
execute if score @s wreath_energy matches 101.. run scoreboard players set @s wreath_energy 100
title @s actionbar [{"text":"Sculk resonance  +","color":"dark_aqua"},{"score":{"name":"*","objective":"wreath_delta"},"color":"aqua"},{"text":" charge","color":"gray"}]
