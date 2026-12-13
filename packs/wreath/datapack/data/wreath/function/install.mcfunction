scoreboard objectives add wreath_used minecraft.used:minecraft.carrot_on_a_stick
scoreboard objectives add wreath_cooldown dummy
scoreboard objectives add wreath_energy dummy
scoreboard objectives add wreath_active dummy
scoreboard objectives add wreath_fade dummy
scoreboard objectives add wreath_init dummy
scoreboard objectives add wreath_ameth minecraft.mined:minecraft.amethyst_cluster
scoreboard objectives add wreath_sculk minecraft.mined:minecraft.sculk
scoreboard objectives add wreath_ameth_old dummy
scoreboard objectives add wreath_sculk_old dummy
scoreboard objectives add wreath_delta dummy
scoreboard objectives add wreath_math dummy
scoreboard players set #amethyst_gain wreath_math 20
scoreboard players set #sculk_gain wreath_math 8
data modify storage wreath:system installed set value 1b
