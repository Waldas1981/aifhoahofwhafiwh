# Advancement rewards are repeatable because both event advancements revoke themselves here.
advancement revoke @s only wreath:veil_attack
advancement revoke @s only wreath:veil_hurt
execute if score @s wreath_active matches 1.. unless score @s wreath_fade matches 1 run function wreath:ability/fade
