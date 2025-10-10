from sqlConnection import *
from itemDictionary import *
import random

# Main handler for usable items
def handle_items(item_name, player):
    if item_name == "Player Locator":
        return player_locator(player), 0
    elif item_name == "Magical Stopwatch":
        return magical_stopwatch()
    elif item_name == "Energy Drink":
        return energy_drink()
    elif item_name == "Gambler's Lucky Coin":
        return gamblers_coin(player)
    elif item_name == "Finnicky Teleporter":
        return finnicky_teleporter(player)
    elif item_name == "Discount Voucher":
        return discount_voucher(player)
    else:
        print(f"Item {item_name} has no function!")
        return False, 0

def extra_ticket_check(price, distance, player):
    # Check if player has extra ticket
    cursor.execute("SELECT id FROM item WHERE player_id = %s and name = 'Extra Ticket' LIMIT 1", (player["id"],))
    response = cursor.fetchone()

    if response is not None and len(response) > 0:
        print(f"\nDistance of flight: {distance}km")

        if distance > 1000: # 1000 is placeholder for now
            print("Distance of flight is too high to use extra ticket.")
            return price

        # Ask player if they want to use it
        choice = None
        while choice not in {"yes", "no"}:
            if choice is not None: print("Invalid choice.\n")
            print("You have an extra ticket, do you want to use it? (yes/no)")
            print(f"Extra Ticket: {item_dictionary['Extra Ticket']['description']}")
            print("Warning! You wont get the ticket back even if you cancel the flight!")
            choice = input("").lower()

        if choice == "n" or choice == "no": # Dont use
            # Return price
            return price
        else:
            # Remove ticket from items
            cursor.execute("DELETE FROM item WHERE id = %s", (response[0],))
            # Set price to new price
            return 0

    # No item found
    return price

def hidden_pass_check(player):
    # Check if player has hidden pass
    cursor.execute("SELECT id FROM item WHERE player_id = %s and name = 'Hidden Terminal Pass' LIMIT 1", (player["id"],))
    response = cursor.fetchone()

    if response is not None and len(response) > 0:
        # Ask player if they want to use it
        choice = None
        while choice not in {"yes", "no"}:
            if choice is not None: print("Invalid choice.\n")
            print("You have a hidden terminal pass, do you want to use it? (yes/no)")
            print(f"Hidden Terminal Pass: {item_dictionary['Hidden Terminal Pass']['description']}")
            choice = input("").lower()

        print("") # Padding

        if choice == "no": # Dont use
            # Return base movement cost
            return 1
        else:
            # Remove pass from items
            cursor.execute("DELETE FROM item WHERE id = %s", (response[0],))
            # Set move cost to 0
            return 0

    # No item found
    return 1

def player_locator(player):
    # Get and list players
    cursor.execute("SELECT screen_name FROM game")
    print("Which player do you want to locate?")
    (i, user_id) = (0, 0)
    print(f"{i} - Cancel")
    for name in cursor.fetchall():
        if name[0] == player["screen_name"]: user_id = i
        i += 1
        print(f"{i} - {name[0]}")

    # Ask which to locate
    choice = None
    while choice is None or choice not in range(1, i + 1):
        try:
            choice = int(input(""))
            if choice == 0: return False
            if choice - 1 == user_id:
                print("Can't locate yourself!")
                choice = None
        except ValueError:
            print("Invalid choice.")

    # Get player's data
    cursor.execute("""
                   SELECT airport.name, airport.ident, game.screen_name
                   FROM airport
                   JOIN game ON airport.ident = game.location
                   WHERE game.id = %s
                """, (choice - 1,))

    player_data = cursor.fetchone()

    print(f"""{player_data[2]}:
    Airport: {player_data[0]}
    ICAO of Airport: {player_data[1]}""")
    return True

def magical_stopwatch():
    choice = None
    while choice not in ("yes", "no"):
        if choice is not None: print("Invalid choice.\n")
        print("Do you want to use the magical stopwatch? (yes/no)")
        choice = input("").lower()

    if choice == "yes":
        return True, -1
    else:
        return False, 0

def energy_drink():
    choice = None
    while choice not in ("yes", "no"):
        if choice is not None: print("Invalid choice.\n")
        print("Do you want to drink the energy drink? (yes/no)")
        choice = input("")

    if choice == "yes":
        return True, -1
    else:
        return False, 0

def gamblers_coin(player):
    # Ask choice
    choice = None
    while choice not in ("yes", "no"):
        if choice is not None: print("Invalid choice.\n")
        print("Do you want to flip the Gambler's Lucky Coin? (yes/no)")
        choice = input("")

    # Cancelled usage
    if choice != "yes":
        return False, 0

    # Get roll
    if random.random() < 0.5:
        # Success
        print("The coin landed on heads! Success!")
        cursor.execute("SELECT id FROM active_effect WHERE player_id = %s and effect_name = %s", (player["id"], "Gambler's Lucky Coin",))
        response = cursor.fetchone()

        if response is None:
            # Add the effect
            cursor.execute("INSERT INTO active_effect (effect_name, duration, player_id) VALUES (%s, %s, %s)",
                           ("Gambler's Lucky Coin", 2, player["id"])) # Unique implementation, 2 not 3
        else:
            # Add onto existing effect
            cursor.execute("UPDATE active_effect SET duration = (SELECT duration FROM active_effect WHERE id = %s) + 2 WHERE id = %s", (response[0], response[0]))

        # Give move for this round and use item
        return True, -1
    else:
        # Failure
        print("The coin landed on tails! Failure!")
        cursor.execute("SELECT id FROM active_effect WHERE player_id = %s and effect_name = %s", (player["id"], "Gambler's Lucky Coin Failure",))
        response = cursor.fetchone()

        if response is None:
            # Add failure effect
            cursor.execute("""INSERT INTO active_effect (effect_name, duration, player_id) VALUES (%s, %s, %s)""",
                           ("Gambler's Lucky Coin Failure", 1, player["id"]))  # Unique implementation, 1 not 2
        else:
            # Add onto existing effect
            cursor.execute(
                "UPDATE active_effect SET duration = (SELECT duration FROM active_effect WHERE id = %s) + 1 WHERE id = %s",
                (response[0], response[0]))

        # Take move from this round and use item
        return True, 1

def finnicky_teleporter(player):
    # Ask if player wants to use item
    choice = None
    while choice not in ("yes", "no"):
        if choice is not None: print("Invalid choice.\n")
        print("Do you want to use the finnicky teleporter? (yes/no)")
        choice = input("").lower()

    if choice == "yes":
        # Ask for icao
        while True:
            choice = input("Enter ICAO of airport (ICAO/cancel): ").lower()
            # Player cancelled
            if choice == "cancel":
                return False, 0
            # Search for icao
            cursor.execute("SELECT name FROM airport WHERE ident = %s", (choice,))
            airport = cursor.fetchone()
            # Look if airport exists
            if airport is None:
                print("Invalid choice.\n")
            else:
                break

        if random.random() <= 0.75:
            # Success
            print(f"The machine whirrs to life, and soon you appear in {airport[0]}!")
            player["location"] = choice.upper()
            input("Press enter to continue...")
            return True, 0
        else:
            print("As soon as you activate the machine, it violently explodes!")
            print("The blast knocks you unconcious, and you wake up after a long time has already passed.")
            input("Press enter to continue...")
            return True, 1000
    else:
        return False, 0

def discount_voucher(player):
    choice = None
    while choice not in ("yes", "no"):
        if choice is not None: print("Invalid choice.\n")
        print("Do you want to use the discount voucher? (yes/no)")
        choice = input("").lower()

    if choice == "yes":
        cursor.execute("SELECT id FROM active_effect WHERE player_id = %s and effect_name = 'Discount Voucher'", (player["id"],))
        response = cursor.fetchone()

        if response is None:
            # Add effect
            cursor.execute("INSERT INTO active_effect (effect_name, duration, player_id) VALUES (%s, %s, %s)", ("Discount Voucher", 1, player["id"]))
        else:
            # Add on top of existing effect
            cursor.execute("UPDATE active_effect SET duration = (SELECT duration FROM active_effect WHERE id = %s) + 1 WHERE id = %s",
            (response[0], response[0]))

        return True, 0
    else:
        return False, 0