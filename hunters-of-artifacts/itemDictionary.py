item_dictionary = {
    # COMMONS
    "Hidden Terminal Pass": { # Implemented
        "description": "Explore once without losing moves.",
        "usable": False,
        "duration": 0,
        "rarity": "common"
    },
    "Energy Drink": { # Implemented
        "description": "Grants +1 move.",
        "usable": True,
        "duration": 0,
        "rarity": "common"
    },
    "Discount Voucher": {
        "description": "Flights for this turn are 20% cheaper. Multiple uses adds to duration.",
        "usable": True,
        "duration": 1,
        "rarity": "common"
    },
    # RARES
    "Extra Ticket": { # Implemented
        "description": "Allows a flight under 1000km to be taken for free.",
        "usable": False,
        "duration": 0,
        "rarity": "rare"
    },
    "Gambler's Lucky Coin": { # Implemented
        "description": "50% chance to give +1 moves for 3 turns, 50% chance for -1 moves for 2 turns.\nMultiple uses adds to duration.",
        "usable": True,
        "duration": 0, # Added separately due to the nature of the item
        "rarity": "rare"
    },

    # EPICS
    "Player Locator": { # Implemented
        "description": "Reveal the exact location of one person.",
        "usable": True,
        "duration": 0,
        "rarity": "epic"
    },
    "Magical Stopwatch": { # Implemented
        "description": "Grants +1 move, and +1 move for next 2 turns. Multiple uses adds to duration.",
        "usable": True,
        "duration": 2,  # Actually 2 due to the way move addition is made
        "rarity": "epic"
    },

    # LEGENDARIES
    "Finnicky Teleporter": { # Implemented
        "description": "75% chance to teleport you to entered location, 25% chance to explode and skip your next turn.",
        "usable": True,
        "duration": 0,
        "rarity": "legendary"
    },
    "Suspicious Package": { # Implemented
        "description": "While you feel an urge to hold onto it, you have no longer have a desire to open it. Usage unknown.",
        "usable": False,
        "duration": 0,
        "rarity": "legendary"
    },

    # ARTIFACTS
    "The Air Baron's Ledger": { # Implemented
        "description": "All flights you take cost 30% less. One of the legendary artifacts.",
        "usable": False,
        "duration": 0,
        "rarity": "artifact"
    },
    "Chrono Locket": { # Implemented
        "description": "Grants +1 move every turn. One of the legendary artifacts.",
        "usable": False,
        "duration": 0,
        "rarity": "artifact"
    },
    "Vault of Infinite Wealth": { # Implemented
        "description": "Grants +750€ every turn. One of the legendary artifacts.",
        "usable": False,
        "duration": 0,
        "rarity": "artifact"
    },
    "Prism of Possibilities": { # Implemented
        "description": "Grants +3 to luck modifier. One of the legendary artifacts.",
        "usable": False,
        "duration": 0,
        "rarity": "artifact"
    }
}
