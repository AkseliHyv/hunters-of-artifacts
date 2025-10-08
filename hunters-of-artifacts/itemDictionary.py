item_dictionary = {
    # COMMONS
    "Hidden Terminal Pass": {
        "description": "Explore once without losing moves",
        "usable": False,
        "duration": 0,
        "rarity": "common"
    },
    "Energy Drink": {
        "description": "Grants +1 move for this turn.",
        "usable": True,
        "duration": 0,
        "rarity": "common"
    },

    # RARES
    "Extra Ticket": {
        "description": "Allows a flight under 1000km to be taken for free.",
        "usable": False,
        "duration": 0,
        "rarity": "rare"
    },
    "Gambler's Lucky Coin": {
        "description": "50% chance to give +1 moves for 3 turns, 50% chance for -1 moves for 2 turns",
        "usable": True,
        "duration": 0, # Added separately due to the nature of the item
        "rarity": "rare"
    },

    # EPICS
    "Player Locator": {
        "description": "Reveal the exact location of one person.",
        "usable": True,
        "duration": 0,
        "rarity": "epic"
    },
    "Magical Stopwatch": {
        "description": "Grants +1 move for 3 turns",
        "usable": True,
        "duration": 2,  # Actually 2 due to move addition
        "rarity": "epic"
    },

    # LEGENDARIES
    "Finnicky Teleporter": {
        "description": "65% chance to teleport you to entered location, 35% chance to explode and skip your next turn.",
        "usable": True,
        "duration": 0,
        "rarity": "legendary"
    },
    "Suspicious Package": {
        "description": "While you feel an urge to hold onto it, you have no longer have a desire to open it. Usage unknown.",
        "usable": False,
        "duration": 0,
        "rarity": "legendary"
    },

    # ARTIFACTS
    "The Air Baron's Ledger": {
        "description": "All flights you take cost 30% less. One of the legendary artifacts.",
        "usable": False,
        "duration": 0,
        "rarity": "artifact"
    },
    "Chrono Locket": {
        "description": "Grants +1 move every turn. One of the legendary artifacts.",
        "usable": False,
        "duration": 0,
        "rarity": "artifact"
    },
    "Vault of Infinite Wealth": {
        "description": "Grants +750€ every turn. One of the legendary artifacts.",
        "usable": False,
        "duration": 0,
        "rarity": "artifact"
    },
    "Prism of Possibilities": {
        "description": "Grants +3 to luck modifier. One of the legendary artifacts.",
        "usable": False,
        "duration": 0,
        "rarity": "artifact"
    }
}
