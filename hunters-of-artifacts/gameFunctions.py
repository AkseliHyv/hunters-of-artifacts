from itemFunctions import *
from sqlConnection import *
from exploreEvents import *
from itemDictionary import *
from geopy.distance import geodesic
import time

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
                option = input("Existing game data found. Continue or start a new game?\n1. Continue\n2. Start a new game\n3. Quit\n")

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
    finished = player_amount = round_amount = modifier = None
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
                round_amount = int(input("How many rounds? (default is 20, type 0 to exit program): "))
        except ValueError:
            print("Round amount must be an integer")
            continue
        if round_amount == 0:
            exit(0)

        # Ask luck modifier
        try:
            if modifier is None:
                modifier = int(input("Game modifier? (default is 1, higher = faster game with rarer events sooner, type 0 to exit program):\n"))

                if modifier == 0:
                    exit(0)

                if modifier < 1:
                    print("Modifier must be atleast 1")
                    modifier = None
                    continue

        except ValueError:
            print("Modifier must be an integer")
            continue

        # Ask names for players
        for i in range(player_amount):
            name = None
            while name is None or len(name) == 0:
                if name is not None:
                    print("Player's name can't be empty!")
                name = input(f"Name of player {i+1}: ")
            players.append(name)

        # Delete old data
        cursor.execute("DELETE FROM goal_reached") # We don't use this, but needs to be cleared regardless first time
        cursor.execute("DELETE FROM active_effect")
        cursor.execute("DELETE FROM item")
        cursor.execute("DELETE FROM game")

        # Set new game state
        cursor.execute("UPDATE game_information SET round = 1, max_round = %s, player_turn = 0, moves = 2, modifier = %s", (round_amount, modifier))

        # Create new data
        i = -1
        for player in players:
            i = i + 1

            if player == "debug":
                money = 1000000
            else:
                money = 1000

            cursor.execute(
                "INSERT INTO game(co2_consumed, co2_budget, id, location, screen_name) VALUES (%s, %s, %s, %s, %s)",
                (0, money, i, "EFHK", player)
            )

            if player == "debug":
                debug_initialization(i)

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
        SELECT round, max_round, player_turn, moves, modifier
        FROM game_information
        """
    )
    game_row = cursor.fetchone()
    game_data = {
        "round": game_row[0],
        "max_round": game_row[1],
        "player_turn": game_row[2],
        "moves": game_row[3],
        "modifier": game_row[4]
    }

    # Turn into dict
    data = {
        "player_data": player_data,
        "game_data": game_data
    }
    return data

# Update game state to db
def update_game_data(data):
    for player in data['player_data']:
        # Update player state
        cursor.execute(
            "UPDATE game SET co2_consumed = %s, co2_budget = %s, location = %s WHERE id = %s",
            (player["co2_consumed"], player["co2_budget"], player["location"], player["id"])
        )

    # Set current round in database
    cursor.execute("UPDATE game_information SET round = %s, player_turn = %s, moves = %s",
                   (data['game_data']["round"], data['game_data']["player_turn"], data['game_data']["moves"]))

def calculate_travel_price(departure, destination, player):
    # Calculate distance of travel between two airports by coordinates
    distance = geodesic((departure["latitude_deg"], departure["longitude_deg"]),
                        (destination["latitude_deg"], destination["longitude_deg"])).km
    distance = round(distance, 2)

    # Calculate ticket price
    price = (distance ** 1.25) * 0.2

    # Check for discount effects
    discount = 1

    # Air Baron's Ledger
    cursor.execute("SELECT count(*) FROM item WHERE player_id = %s and name = %s", (player["id"], "The Air Baron's Ledger"))
    if cursor.fetchone()[0] > 0:
        discount -= 0.3

    # Discount Voucher
    cursor.execute("SELECT count(*) FROM active_effect WHERE player_id = %s and effect_name = %s", (player["id"], "Discount Voucher"))
    if cursor.fetchone()[0] > 0:
        discount -= 0.2

    price = round(max(price * discount, 0), 2)

    return price, distance

# Check if a player can travel to a location.
# Returns None if something is incorrect
# Otherwise returns a dictionary with travel information
def check_travel(new_location, player):
    # Validate new location
    if not isinstance(new_location, str) or len(new_location) != 4:
        return None
    if new_location == player["location"]:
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

    # Check if validation exists
    if destination is None:
        return None

    # Convert it into dictionary
    destination = {
        "ident": destination[0],
        "name": destination[1],
        "latitude_deg": destination[2],
        "longitude_deg": destination[3],
    }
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

    # calculate price
    price, distance = calculate_travel_price(departure, destination, player)
    price = extra_ticket_check(price, distance, player)

    # is user allowed to travel? (True or False)
    can_go = player["co2_budget"] >= price
    return {
        "can_travel": can_go,
        "price": price,
        "distance": distance,
        "departure": departure,
        "destination": destination
    }

# Handle airport search
def find_airports(player, option):
    low, high = 0, 0
    if isinstance(option, int):
        low = max(option - 200, 0)
        high = max(option + 200, 400)
    elif option == "closest":
        low = 0
        high = 400
    elif option == "furthest":
        max_distance = (player["co2_budget"] / 0.2) ** 0.8
        low = max_distance - 400
        high = max_distance
    return list_airports(player, (low, high))

# Travel to a new location
def travel(new_location, player, price, distance):
    # Round the price first to the precision of 2 decimals
    round(price, 2)
    # Update the location
    player["location"] = new_location
    player["co2_consumed"] += distance
    player["co2_budget"] -= price

# Handle user travel selection
def handle_travel(player):
    # Loop until user successfully travels somewhere or cancels this action
    while True:
        option = input(f"\nYou are currently located in {player['location']}. Please choose an option (Option number/cancel):\n1. Closest airports\n2. Farthest airports\n3. Airports by distance\n4. Travel by ICAO\n")
        if option == "1": # List closest airports a player can travel to
            find_airports(player, "closest")
        elif option == "2": # List furthest airports a player can travel to
            find_airports(player, "furthest")
        elif option == "3": # List airports by distance
            while True:
                distance = input("\nEnter distance (Distance in km/cancel): ")
                if distance.lower() == "cancel":
                    break
                try:
                    find_airports(player, int(distance))
                except ValueError:
                    print("Invalid input. Enter a number or cancel.")
                break
        elif option == "4": # Travel to an airport
            while True:
                new_location = input("\nWhere would you like to go? (ICAO/cancel)\n")
                if new_location.lower() == "cancel":
                    break
                if new_location == player["location"]:
                    print("You can't travel to an airport you are currently at.")
                    continue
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

                confirm = input(f"Would you like to take this flight? (yes/no)\n")
                if confirm != "yes":
                    continue
                travel(new_location, player, check["price"], check["distance"])
                print(f"Successfully traveled to {new_location}!\n"
                      f"New account balance: {player['co2_budget']}€")
                input("Press Enter to continue...")
                return 1
        else:
            return 0

def list_airports(player, range_km):
    min_km, max_km = range_km

    cursor.execute(
        """
        SELECT airport.latitude_deg AS player_latitude_deg, airport.longitude_deg AS player_longitude_deg
        FROM game
        INNER JOIN airport ON game.location = airport.ident
        WHERE game.id = %s
        """,
        (player["id"],)
    )
    player_latitude_deg, player_longitude_deg = cursor.fetchone()

    query = """
    SELECT 
        ident,
        name,
        latitude_deg,
        longitude_deg,
        (
            6371 * ACOS(
                COS(RADIANS(%s)) 
                * COS(RADIANS(latitude_deg)) 
                * COS(RADIANS(longitude_deg) - RADIANS(%s)) 
                + SIN(RADIANS(%s)) 
                * SIN(RADIANS(latitude_deg))
            )
        ) AS distance_km
    FROM airport
    WHERE (
        6371 * ACOS(
            COS(RADIANS(%s)) 
            * COS(RADIANS(latitude_deg)) 
            * COS(RADIANS(longitude_deg) - RADIANS(%s)) 
            + SIN(RADIANS(%s)) 
            * SIN(RADIANS(latitude_deg))
        )
    ) BETWEEN %s AND %s AND type = 'large_airport' AND scheduled_service = 'yes'
    ORDER BY distance_km;
    """

    params = (
        player_latitude_deg, player_longitude_deg, player_latitude_deg, # first distance calc
        player_latitude_deg, player_longitude_deg, player_latitude_deg, # repeat for WHERE
        min_km, max_km
    )

    cursor.execute(query, params)

    airport_columns = [desc[0] for desc in cursor.description]
    # player_data is a list of dictionaries
    results = [dict(zip(airport_columns, row)) for row in cursor.fetchall()]

    print(f"\nFound {len(results)} airports between {round(min_km, 2)}-{round(max_km, 2)} km:")

    for airport in results:
        distance = geodesic((player_latitude_deg, player_longitude_deg),
                            (airport["latitude_deg"], airport["longitude_deg"])).km
        distance = round(distance, 2)
        print(f"{airport['ident']} - {airport['name']}, {distance}km")
    input("Press Enter to continue...")

def handle_info(player):
    print(f"\nYour information:\nLocation: {player['location']}\nMoney: {round(player['co2_budget'], 2)}€\nTravelled: {player['co2_consumed']}km")
    cursor.execute(
        """
        SELECT 
            game.screen_name,
            item.name,
            COUNT(*) AS item_count
        FROM item
        JOIN game ON item.player_id = game.id
        WHERE item.rarity = 'artifact'
        GROUP BY item.player_id, game.screen_name, item.name
        """
    )
    # converting into a list of dictionaries
    item_columns = [desc[0] for desc in cursor.description]
    items = [dict(zip(item_columns, row)) for row in cursor.fetchall()]
    print("\nPlayers have the following artifacts:")
    if len(items) == 0:
        print("No artifacts found")
    for item in items:
        print(f"{item['screen_name']} - {item['item_count']}x {item['name']}")
    input("\nPress Enter to continue...")

# Check if a player can steal during their move.
# Returns True or False
def can_steal(player):
    cursor.execute(
        """
        SELECT EXISTS (
            SELECT 1
            FROM game
            JOIN item ON item.player_id = game.id
            WHERE NOT(game.id = %s) AND game.location = %s AND item.rarity = 'artifact'
        )
        """,
        (player["id"],player["location"],)
    )
    (can_steal,) = cursor.fetchone()
    return True if can_steal == 1 else False

# Internal function for stealing an artifact
def steal_artifact(player_id, artifact_id):
    try:
        cursor.execute(
            """
            UPDATE item
            SET player_id = %s
            WHERE id = %s
            """,
            (player_id, artifact_id,)
        )
    except Exception as e:
        print("Failed to steal artifact.")

# Steal handler for menu
def handle_steal(player):
    if not can_steal(player):
        print("You can only steal when you are at the same airport as someone else, and when someone has some artifacts to steal")
        return 0
    cursor.execute(
        """
        SELECT item.id, game.screen_name, item.name
        FROM item
        JOIN game ON item.player_id = game.id
        WHERE game.id != %s AND game.location = %s AND item.rarity = 'artifact'
        """,
        (player["id"],player["location"],)
    )
    # Convert to a list of dictionaries
    artifacts_columns = [desc[0] for desc in cursor.description]
    artifacts = [dict(zip(artifacts_columns, row)) for row in cursor.fetchall()]
    while True:
        print("\nArtifacts you can steal:")
        for i, artifact in enumerate(artifacts, start=1): # List artifacts
            print(f"{i}. {artifact['screen_name']} - {artifact['name']} ({artifact['id']})")
        option = input("\nChoose an option (Option number/cancel): ")
        if option.lower() == "cancel":
            return 0
        if not option.isdigit():
            print("Invalid option.")
            continue
        index = int(option) - 1 # Convert to zero-based index
        if 0 <= index < len(artifacts):
            selected_artifact = artifacts[index]
            print(f"\nSelected artifact: {selected_artifact['name']}")
            confirm = input(f"Would you like to steal it? (yes/no): ")
            if confirm.lower() == "yes":
                steal_artifact(player["id"], selected_artifact["id"])
                print(f"\nHehe, {selected_artifact['name']} successfully stolen.")
                return 1
            else:
                print("Canceled.")
                continue
        else:
            print("Invalid option, number out of range.")
            continue
        return 0

# Handle player turn option selection
def handle_choice(player_choice, player, data):
    choice = None
    if player_choice == "1": # Info
        handle_info(player)
        return 0
    elif player_choice == "2": # Explore
        return explore_event_handler(player, data)
    elif player_choice == "3": # Travel
        return handle_travel(player)
    elif player_choice == "4": # Items
        return show_items(player)
    elif player_choice == "5": # Shop
        return shop(player, data["game_data"])
    elif player_choice == "6": # Shop
        return handle_steal(player)
    elif player_choice == "9": # Exit
        while choice is None or choice not in ("1", "2"):
            choice = input("Are you sure you want to quit?\n1. Yes\n2. No\n")
        if choice == "1": exit(0)
        elif choice == "2": return 0
    else: return 0

# Show player items
def show_items(player):
    # Get items from database
    cursor.execute("SELECT name, count(*) FROM item WHERE player_id = %s GROUP BY name", (player["id"],))
    items = cursor.fetchall()

    # If player has no items, return
    if not items:
        print("No items.")
        input("Press Enter to continue...")
        return 0

    # Else, store all items temporarily into a dictionary, and print them
    player_item_dict = {}
    full_text = ""
    i = 1
    for item in items:
        (name, count) = (item[0], item[1])
        player_item_dict[i] = name
        try:
            item_data = item_dictionary[name]
            line = f""" {i}. {count}x {name}:
            - {item_data["description"]}
            - {item_data["rarity"]}\n"""
            full_text += line
        except KeyError:
            line = f""" {i}. {count}x {name}:
            - This item has malformed. Do not use it
            - Error\n"""
            full_text += line
        i += 1

    return handle_item_usage(player, player_item_dict, full_text)

def handle_item_usage(player, player_items, full_text):
    # While loop to handle user input
    while True:
        print('\n'+full_text)

        # Ask for user input
        try:
            action = int(input("Select item to use or type 0 to continue: "))
        except ValueError:
            print("Invalid input.")
            continue

        if action == 0: # Exit
            finished = True
            return 0

        # Check if selected item is in list
        item_name = player_items.get(action)
        if item_name is None:
            print("Invalid choice.")
            continue

        # Ensure that item is actually defined
        if item_dictionary.get(item_name) is None:
            print(f"Item {item_name} does not exist, this is an error that should never happen unless an item with a wrong name is given.")
            input("Press Enter to continue...")
            return 0

        # Check if item is usable
        if not item_dictionary[item_name]["usable"]:
            print("Item is not usable.")
            input("Press Enter to continue...")
            continue

        print("")  # Padding
        used_item, turns_taken = handle_items(item_name, player) # Item usage function

        # Return if player cancelled item usage
        if used_item is None or used_item is False:
            return 0

        # Check if player already has item's effect
        cursor.execute("SELECT id, duration FROM active_effect WHERE effect_name = %s and player_id = %s", (item_name, player["id"],))
        result = [list(row) for row in cursor.fetchall()]

        # If player does not have the item yet, add it
        if len(result) == 0:
            cursor.execute("INSERT INTO active_effect (effect_name, player_id, duration) VALUES (%s, %s, %s)",
                (item_name, player["id"], item_dictionary[item_name]["duration"]))
        # Player has item effect, add to duration instead
        else:
            cursor.execute("UPDATE active_effect SET duration = %s WHERE id = %s", (result[0][1] + item_dictionary[item_name]["duration"], result[0][0],))

        # Remove item from stored items in database
        cursor.execute("DELETE FROM item WHERE name = %s AND player_id = %s LIMIT 1",
            (item_name, player["id"]))

        # Edge case for if no turns_taken is defined
        if turns_taken is None:
            turns_taken = 0

        return turns_taken

# Calculate points at end of game
def get_results(data):
    # Create point dictionary for players
    players_dict = {}
    for player in data["player_data"]:
        players_dict[player["screen_name"]] = 0

    print("\nLet's see who wins!")
    time.sleep(2)

    point_index = 0
    while point_index < 4:
        os.system('cls' if os.name == 'nt' else 'clear')
        # Print the score after each point addition
        print("Scores:")
        for player in players_dict:
            print(f"{player}: {players_dict[player]} points")
        print("")

        # Money category
        if point_index == 0:
            print("Category 1: Current Balance")
            winner = ""
            most_money = -1
            for player in data["player_data"]:
                print(f"{player['screen_name']}: {player['co2_budget']}€")
                if player["co2_budget"] > most_money:
                    most_money = player["co2_budget"]
                    winner = player["screen_name"]
            print(f"\nWinner of this category is {winner}!")
            players_dict[winner] += 1

        # Travelled category
        if point_index == 1:
            print("Category 2: Total Distance Travelled")
            winner = ""
            most_travelled = -1
            for player in data["player_data"]:
                print(f"{player['screen_name']}: {player['co2_consumed']}km")
                if player["co2_consumed"] > most_travelled:
                    most_travelled = player["co2_consumed"]
                    winner = player["screen_name"]
            print(f"\nWinner of this category is {winner}!")
            players_dict[winner] += 1

        # Artifacts collected
        if point_index == 2:
            print("Category 3: Artifacts Held")
            for player in data["player_data"]:
                cursor.execute("SELECT count(*) FROM item WHERE player_id = %s and rarity = 'artifact' GROUP BY rarity", (player["id"],))
                artifacts = cursor.fetchone()
                if artifacts == None: artifacts = [0,]
                print(f"{player['screen_name']}: {artifacts[0]}x Artifacts")
                players_dict[player["screen_name"]] += artifacts[0]

        if point_index == 3:
            print(f"Congratulations {max(players_dict, key=players_dict.get)}, you won!")

        input("Press Enter to continue...")
        point_index += 1

    # quit game
    exit(0)

def update_effects(players):
    # Remove one round from each active effect of player, removing if reaches 0
    for player in players:
        cursor.execute("SELECT id, duration FROM active_effect WHERE player_id = %s", (player["id"],))
        for effect in cursor.fetchall():
            if effect[1] - 1 <= 0:
                # Delete active effect from table
                cursor.execute("DELETE FROM active_effect WHERE player_id = %s and id = %s", (player["id"], effect[0]))
            else:
                # Lower the duration of active effect
                cursor.execute("UPDATE active_effect SET duration = %s WHERE id = %s", (effect[1] - 1, effect[0]))

def apply_artifacts(player):
    # Add duration for each artifact in players possession
    cursor.execute("SELECT name FROM item WHERE player_id = %s and rarity = 'artifact' GROUP BY name", (player["id"],))
    artifacts = cursor.fetchall()

    # If no artifacts, quit
    if artifacts is None:
        return

    for artifact in artifacts:
        cursor.execute("INSERT INTO active_effect (effect_name, duration, player_id) VALUES (%s, %s, %s)", (artifact[0], 0, player["id"]))

# For debug players
def debug_initialization(id):
    # Give 10 of each item
    for item_name, item_data in item_dictionary.items():
        for i in range(10):
            cursor.execute("INSERT INTO item (name, player_id, rarity) VALUES (%s, %s, %s)", (item_name, id, item_data["rarity"]))

# Initialize player's turn, and return how many moves they will have
def initialize_player_turn(player):
    # Apply player's artifacts
    apply_artifacts(player)

    # Set default moves amount
    moves = 2

    # Check for each active effect
    cursor.execute("SELECT effect_name FROM active_effect WHERE player_id = %s", (player["id"],))
    for effect in cursor.fetchall():
        # Check for Magical Stopwatch
        if effect[0] == "Magical Stopwatch":
            moves += 1

        # Check for Gambler's Lucky Coin
        if effect[0] == "Gambler's Lucky Coin":
            moves += 1

        # Check for Gambler's Lucky Coin Failure
        if effect[0] == "Gambler's Lucky Coin Failure":
            moves -= 1

        # Check for Chrono Locket
        if effect[0] == "Chrono Locket":
            moves += 1

        # Check for Vault of Infinite Wealth
        if effect[0] == "Vault of Infinite Wealth":
            player["co2_budget"] += 750

    return moves

def shop(player, game_data):
    # If less than half of the rounds have passed
    if game_data["round"] < game_data["max_round"] // 2:
        print(f"The shop is locked. It opens at round {game_data['max_round'] // 2}.")
        return 0

    # Price of each rarity
    prices = {
        "common": 600,
        "rare": 1200,
        "epic": 1800,
        "legendary": 2400
    }

    # Get shop data
    shop_items = {}
    i = 1
    for item_name, item_data in item_dictionary.items():
        if item_data["rarity"] != "artifact":
            shop_items[i] = item_name
            i += 1

    while True:
        print("\nShop:")
        print("0. Exit")
        for index, name in shop_items.items():
            print(f"{index}. {name} - {prices[item_dictionary[name]['rarity']]}€")

        # Ask what item player wants to buy
        choice = None
        while choice not in range(len(shop_items) + 1):
            try:
                choice = int(input(f"\nChoose an option (your money: {player['co2_budget']}€): "))
            except ValueError:
                print("Invalid input.")

        if choice == 0:
            return 0

        # Ensure player has money for item
        buy_choice = shop_items[choice]
        if player["co2_budget"] < prices[item_dictionary[buy_choice]["rarity"]]:
            print("You don't have enough money for this item!")
            input("Press Enter to continue...")
            continue

        choice = None
        while choice not in ("yes", "no"):
            if choice is not None: print("Invalid input.\n")
            print(f"Do you want to buy {buy_choice} for {prices[item_dictionary[buy_choice]['rarity']]}€? (yes/no):")
            choice = input()

        if choice == "yes":
            player["co2_budget"] -= prices[item_dictionary[buy_choice]["rarity"]]
            cursor.execute("INSERT INTO item (name, player_id, rarity) VALUES (%s, %s, %s)",
                           (buy_choice, player["id"], item_dictionary[buy_choice]["rarity"]))