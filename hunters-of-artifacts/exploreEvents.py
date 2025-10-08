from sqlConnection import *
from explore_events.common_events import *
from explore_events.rare_events import *
from explore_events.epic_events import *
from explore_events.legendary_events import *
from itemFunctions import *
import math
import random

def explore_event_handler(player, data):
    # Base rates
    common = 70  # 70%
    rare = 90  # 20%
    epic = 97  # 7%
    legendary = 100  # 3%

    # Multiplier for luck on travelling
    distance_multiplier = (player["co2_consumed"] // 2000) + 1
    modifier = data['game_data']['modifier'] * distance_multiplier

    # Check for prism artifact
    cursor.execute("SELECT count(*) FROM item WHERE player_id = %s and name = 'Prism of Possibilities'", (player["id"],))
    if cursor.fetchone()[0] > 0:
        modifier += 3

    # Caps for events based on distance travelled
    if player["co2_consumed"] < 1250 / data['game_data']['modifier']:
        max_roll = 70
    elif player["co2_consumed"] < 3000 / data['game_data']['modifier']:
        max_roll = 90
    elif player["co2_consumed"] < 6000 / data['game_data']['modifier']:
        max_roll = 97
    else:
        max_roll = 100

    # Check if player has hidden terminal pass
    moves_taken = hidden_pass_check(player)

    # Roll for event rarity, modifier is to balance rarity with game length
    roll = 0
    for i in range(0, int(modifier)):
        reroll = random.randint(0, max_roll)
        if reroll > roll:
            roll = reroll

    if roll <= common: # Common event
        return common_event_handler(player, data, moves_taken)

    elif roll <= rare: # Rare event
        return rare_event_handler(player, data, moves_taken)

    elif roll <= epic: # Epic event
        return epic_event_handler(player, data, moves_taken)

    elif roll <= legendary: # Legendary event
        return legendary_event_handler(player, data, moves_taken)