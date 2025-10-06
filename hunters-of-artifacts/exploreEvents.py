from sqlConnection import *
import math
import random

def explore_event_handler(player, data):
    # Base rates
    common = 70  # 70%
    rare = 90  # 20%
    epic = 97  # 7%
    legendary = 100  # 3%

    # Multiplier for luck on travelling
    distance_multiplier = player["co2_consumed"] // 2000
    modifier = data['game_data']['modifier'] * distance_multiplier

    # Roll for event rarity, modifier is to balance rarity with game length
    roll = 0
    for i in range(0, int(modifier)):
        reroll = random.randint(0, 100)
        if reroll > roll:
            roll = reroll

    if roll <= common: # Common event
        common_event_handler(player, data)

    elif roll <= rare: # Rare event
        rare_event_handler(player, data)

    elif roll <= epic: # Epic event
        epic_event_handler(player, data)

    elif roll <= legendary: # Legendary event
        legendary_event_handler(player, data)

def common_event_handler(player, data):
    return

def rare_event_handler(player, data):
    return

def epic_event_handler(player, data):
    return

def legendary_event_handler(player, data):
    return