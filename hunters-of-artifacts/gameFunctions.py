from sqlConnection import *
from classes import *
from itemDictionary import *
from geopy.distance import geodesic
import random

# Runs at program start
def game_initialization():
    option = None
    try:
        # Search for existing data
        cursor.execute("SELECT * FROM game")
        rows = cursor.fetchall()

        if len(rows) == 0:
            game_creation() # Create new game
            return None

        else:
            # Ask whether player wants to continue or start a new game
            while option is None or option not in ("1", "2", "3"):
                if option is not None: print("Invalid option, please type 1, 2, or 3")
                option = input("Existing game data found. Continue or start a new game?\n 1 - Continue\n 2 - Start a new game\n 3 - Quit\n")

            # Handle user option
            if option == "1":
                return None
            elif option == "2":
                game_creation()
            else:
                exit(0)

    except mysql.connector.errors.ProgrammingError:
        print('Failed to connect to database, check .env | game_initialization()')

# Runs from game_initialization() to create or fetch game state
def game_creation():
    finished = player_amount = round_amount = None
    players = []
    while finished is None:
        # Ask player amount
        try:
            if player_amount is None:
                player_amount = int(input("How many players? (type 0 to exit program): "))
        except ValueError:
            print("Player amount must be an integer")
            continue
        if player_amount == 0:
            exit(0)

        # Ask round amount
        try:
            if round_amount is None:
                round_amount = int(input("How many rounds? (type 0 to exit program): "))
        except ValueError:
            print("Round amount must be an integer")
            continue
        if round_amount == 0:
            exit(0)

        # Ask names for players
        for i in range(player_amount):
            name = None
            while name is None or len(name) == 0:
                if name is not None:
                    print("Player's name can't be empty!")
                name = input(f"Name of player {i+1}: ")
            players.append(name)

        # Delete old data
        cursor.execute("DELETE FROM goal_reached") # We don't use this, but needs to be cleared regardless
        cursor.execute("DELETE FROM active_item")
        cursor.execute("DELETE FROM active_effect")
        cursor.execute("DELETE FROM item")
        cursor.execute("DELETE FROM game")

        # Set new game state
        cursor.execute("UPDATE game_information SET round = 1, max_round = %s", (round_amount,))

        # Create new data
        i = -1
        for player in players:
            i = i + 1
            cursor.execute(
                "INSERT INTO game(co2_consumed, co2_budget, id, location, screen_name) VALUES (%s, %s, %s, %s, %s)",
                (0, 5000, i, "EFHK", player)
            )

        finished = True

# Used to fetch game info
def get_game_data():
    # Fetch player info
    cursor.execute(
        """
        SELECT id, co2_consumed, co2_budget, location, screen_name
        FROM game
        """
    )
    player_columns = [desc[0] for desc in cursor.description]
    # player_data is a list of dictionaries
    player_data = [dict(zip(player_columns, row)) for row in cursor.fetchall()]

    # Fetch game progress
    cursor.execute(
        """
        SELECT round, max_round
        FROM game_information
        """
    )
    game_row = cursor.fetchone()
    game_data = {
        "round": game_row[0],
        "max_round": game_row[1]
    }

    # Turn into object
    data = Data(player_data, game_data)

    return data

# Update game state to db
def update_game_data(data):
    for player in data.player_data:
        # Update player state
        cursor.execute(
            "UPDATE game SET co2_consumed = %s, co2_budget = %s, location = %s WHERE id = %s",
            (player["co2_consumed"], player["co2_budget"], player["location"], player["id"])
        )

        # Remove one round from each active item of player, removing if reaches 0
        cursor.execute("SELECT id, duration FROM active_item WHERE player_id = %s", (player["id"],))
        for item in cursor.fetchall():
            if item[1] - 1 == 0:
                cursor.execute("DELETE FROM active_item WHERE player_id = %s and id = %s", (player["id"], item[0]))
            else:
                cursor.execute("UPDATE active_item SET duration = %s WHERE id = %s", (item[1] - 1, item[0]))

    # Set current round in database
    cursor.execute("UPDATE game_information SET round = %s", (data.game_data[0][0],))

# Check if a player can travel to a location.
# Returns None if something is incorrect
# Otherwise returns a dictionary with travel information
def check_travel(new_location, player):
    # Validate new location
    if not isinstance(new_location, str) or len(new_location) != 4:
        return None
    # Fetch destination airport
    cursor.execute(
        """
        SELECT ident, name, latitude_deg, longitude_deg FROM airport
        WHERE ident = %s
        """,
        (new_location,)
    )
    destination = cursor.fetchone()
    # Convert it into dictionary
    destination = {
        "ident": destination[0],
        "name": destination[1],
        "latitude_deg": destination[2],
        "longitude_deg": destination[3],
    }
    # Check if validation exists
    if destination is None:
        return None
    # Fetch departure airport
    cursor.execute(
        """
        SELECT airport.ident, airport.name, airport.latitude_deg, airport.longitude_deg
        FROM game
        INNER JOIN airport ON game.location = airport.ident
        WHERE game.id = %s
        """,
        (player["id"],)
    )
    departure = cursor.fetchone()
    # Convert it into dictionary
    departure = {
        "ident": departure[0],
        "name": departure[1],
        "latitude_deg": departure[2],
        "longitude_deg": departure[3],
    }
    # Calculate distance of travel between two airports by coordinates
    distance = geodesic((departure["latitude_deg"], departure["longitude_deg"]), (destination["latitude_deg"], destination["longitude_deg"])).km
    distance = round(distance, 2)
    # Calculate ticket price
    price = 0.4 * distance
    price = round(price, 2)
    # Make price_events dictionary
    price_events = {
        "event1": [1.15, "Heavy winds, 15 % increase in flight cost"],
        "event2": [1.30, "Snow storm, 30 % increase in flight cost"],
        "event3": [0.85, "Favourable winds, 15 % decrease in flight cost"],
        "event4": [0.70, "Ticket discount, 30 % decrease in flight cost"],
    }
    # Price_event
    price_event = False
    price_event_chance = random.randint(0, 100)
    if price_event_chance >= 50:
        price_event = True
        what_event = random.randint(1, 4)
        price_modifier = price_events[f"event{what_event}"][0]
        event_price = price * price_modifier
        if what_event == 1:
            print("There are heavy winds, your ticket cost is increased by 15%.")
        elif what_event == 2:
            print("There is a snow storm, your ticket price is increased by 30%.")
        elif what_event == 3:
            print("The winds are favourable, your ticket price is decreased by 15%.")
        elif what_event == 4:
            print("You get a ticket discount, your ticket price is decreased by 30%.")
    # is user allowed to travel, when no event? (True or False)
    if price_event == False:
        can_go = player["co2_budget"] >= price
        return {
        "can_travel": can_go,
        "price": price,
        "distance": distance,
        "departure": departure,
        "destination": destination
    }
    # is user allowed to travel, when event active? (True or False)
    elif price_event == True:
        can_go = player["co2_budget"] >= event_price
        return {
            "can_travel": can_go,
            "price": event_price,
            "distance": distance,
            "departure": departure,
            "destination": destination
        }

# Travel to a new location
def travel(new_location, player, price):
    # Round the price first to the precision of 2 decimals
    round(price, 2)
    # Update the location
    player["location"] = new_location
    player["co2_consumed"] += price
    player["co2_budget"] -= price

# Handle user travel selection
# Returns 1 (travel successful) or 0 (travel cancelled), which is then used in handle_choice()
def handle_travel(player):
    # Loop until user successfully travels somewhere or cancels this action
    while True:
        new_location = input("Where would you like to go? (ICAO/cancel)\n")
        if new_location == "cancel":
            return 0
        # Fetch travel information
        check = check_travel(new_location, player)
        # check is None if something went wrong
        if check is None:
            print("Invalid input. Try again.")
            continue
        print(f"\nTicket:\n"
              f"Departure: {check['departure']['ident']} - {check['departure']['name']}\n"
              f"Destination: {check['destination']['ident']} - {check['destination']['name']}\n"
              f"Account balance: {player['co2_budget']}€\n"
              f"Ticket price: {check['price']}€\n"
              f"Distance: {check['distance']}km\n")
        # Prevent user from travelling if it is not possible
        if check["can_travel"] == False:
            print("You can't take this flight")
            continue
        confirm = input(f"Would you like to take this flight? (y/n)\n")
        if confirm != "y":
            continue
        travel(new_location, player, check["price"])
        print(f"Successfully traveled to {new_location}!\n"
              f"New account balance: {player['co2_budget']}€")
        input("Press Enter to continue...")
        return 1

# Handle player turn option selection
def handle_choice(player_choice, player):
    choice = None

    if player_choice == "1":
        print(f"Location: {player['location']}\nMoney: ${player['co2_budget']}\nTravelled: {player['co2_consumed']}km")
        input("Press Enter to continue...")
        return 0
    elif player_choice == "2":
        print("2")
        return 1
    elif player_choice == "3":
        return handle_travel(player)
    elif player_choice == "4":
        show_items(player)
        return 0
    elif player_choice == "5":
        while choice is None or choice not in ("1", "2"):
            choice = input("Are you sure you want to quit?\nGame last saved start of this round.\n 1 - Yes\n 2 - No\n")
        if choice == "1": exit(0)
        elif choice == "2": return 0

# Show player items
def show_items(player):
    # Get items from database
    cursor.execute("SELECT name, count(*) FROM item WHERE player_id = %s GROUP BY name", (player["id"],))
    items = cursor.fetchall()

    # If player has no items, return
    if len(items) == 0:
        print("No items.")
        input("Press Enter to continue...")
        return

    # Else, store all items temporarily into a dictionary
    i = 0
    player_item_dict = {}
    for item in items:
        i += 1
        player_item_dict[i] = item[0]
        if item[1] > 1:
            print(f"{i} - {item[1]} {item[0]}s")
        else:
            print(f"{i} - {item[0]}")

    # While loop to get user input
    finished = False
    while not finished:
        try:
            action = int(input("Select item to use or type 0 to continue:\n"))
        except ValueError:
            print("Invalid input.")
            continue

        if action == 0:
            finished = True
            continue

        # Check if selected item is in dict, add to active items if is
        item_name = player_item_dict.get(action)
        if item_name is None:
            print("Invalid choice.")
            continue
        elif item_dictionary[item_name] is None:
            print(f"Item {item_name} does not exist, this is an error that should never happen unless an item with a wrong name is given.")
            input("Press Enter to continue...")
        else:
            if item_dictionary[item_name]["usable"]:
                cursor.execute("SELECT id, duration FROM active_item WHERE item_name = %s and player_id = %s", (item_name, player[0],))
                result = [list(row) for row in cursor.fetchall()]
                # If player does not have the item yet
                if len(result) == 0:
                    cursor.execute("INSERT INTO active_item (item_name, player_id, duration) VALUES (%s, %s, %s)",
                        (item_name, player[0], item_dictionary[item_name]["duration"])
                    )
                # Player has item, add to duration instead
                else:
                    cursor.execute("UPDATE active_item SET duration = %s WHERE id = %s", (result[0][1] + item_dictionary[item_name]["duration"], result[0][0],))

                # Remove item from stored items in database
                cursor.execute(
                    "DELETE FROM item WHERE name = %s AND player_id = %s LIMIT 1",
                    (item_name, player[0])
                )
            else:
                print("Item is not usable.")
                input("Press Enter to continue...")
        finished = True
        continue

    return

# Calculate points at end of game
def get_results():
    print("Everyone is a winner or something (not implemented)")