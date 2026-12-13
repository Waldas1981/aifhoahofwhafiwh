scoreboard players operation @s wreath_delta = @s wreath_ameth
scoreboard players operation @s wreath_delta -= @s wreath_ameth_old
scoreboard players operation @s wreath_ameth_old = @s wreath_ameth
scoreboard players operation @s wreath_delta *= #amethyst_gain wreath_math
scoreboard players operation @s wreath_energy += @s wreath_delta
execute if score @s wreath_energy matches 101.. run scoreboard players set @s wreath_energy 100
title @s actionbar [{"text":"Amethyst resonance  +","color":"light_purple"},{"score":{"name":"*","objective":"wreath_delta"},"color":"aqua"},{"text":" charge","color":"gray"}]
