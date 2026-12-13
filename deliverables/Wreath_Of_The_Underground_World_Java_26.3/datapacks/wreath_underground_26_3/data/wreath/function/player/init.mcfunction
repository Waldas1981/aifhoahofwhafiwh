scoreboard players set @s wreath_init 1
scoreboard players set @s wreath_energy 100
scoreboard players set @s wreath_cooldown 0
scoreboard players set @s wreath_active 0
scoreboard players set @s wreath_fade 0
scoreboard players set @s wreath_delta 0
scoreboard players set @s wreath_ameth_old 0
scoreboard players set @s wreath_sculk_old 0
execute if score @s wreath_ameth matches 0.. run scoreboard players operation @s wreath_ameth_old = @s wreath_ameth
execute if score @s wreath_sculk matches 0.. run scoreboard players operation @s wreath_sculk_old = @s wreath_sculk
