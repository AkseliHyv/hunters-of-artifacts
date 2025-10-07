from sqlConnection import *
from classes import *
from geopy.distance import geodesic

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
        cursor.execute("DELETE FROM goal_reached")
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
        cursor.execute(
            """
            UPDATE game SET co2_consumed = %s, co2_budget = %s, location = %s WHERE id = %s
            """,
            (player["co2_consumed"], player["co2_budget"], player["location"], player["id"])
        )

    cursor.execute("UPDATE game_information SET round = %s", (data.game_data[0][0],))

def calculate_travel_price(departure, destination):
    # Calculate distance of travel between two airports by coordinates
    distance = geodesic((departure["latitude_deg"], departure["longitude_deg"]),
                        (destination["latitude_deg"], destination["longitude_deg"])).km
    distance = round(distance, 2)
    # Calculate ticket price
    price = 0.4 * distance
    price = round(price, 2)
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
    # is user allowed to travel? (True or False)
    price, distance = calculate_travel_price(departure, destination)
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
        low = player["co2_budget"] - 400
        high = player["co2_budget"]
    return list_airports(player, (low, high))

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
        option = input(f"\nYou are currently located in {player['location']}. Please choose an option (Option number/cancel):\n1. Closest airports\n2. Farthest airports\n3. Airports by distance\n4. Travel by ICAO\n")
        if option == "1": # List closest airports a player can travel to
            find_airports(player, "closest")
        elif option == "2": # List furthest airports a player can travel to
            find_airports(player, "furthest")
        elif option == "3": # List airports by distance
            while True:
                distance = input("\nEnter distance (Distance in km/cancel): ")
                if distance == "cancel":
                    break
                try:
                    find_airports(player, int(distance))
                except ValueError:
                    print("Invalid input. Enter a number or cancel.")
                break
        elif option == "4": # Travel to an airport
            while True:
                new_location = input("\nWhere would you like to go? (ICAO/Option number/cancel)\n")
                if new_location == "cancel":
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
                confirm = input(f"Would you like to take this flight? (y/n)\n")
                if confirm != "y":
                    continue
                travel(new_location, player, check["price"])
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

    print(f"\nFound {len(results)} airports between {min_km}-{max_km} km:")

    for airport in results:
        distance = geodesic((player_latitude_deg, player_longitude_deg),
                            (airport["latitude_deg"], airport["longitude_deg"])).km
        distance = round(distance, 2)
        print(f"{airport['ident']} - {airport['name']}, {distance}km")
    input("Press Enter to continue...")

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
    cursor.execute("SELECT name, count(*) FROM item WHERE player_id = %s GROUP BY name", (player["id"],))
    items = cursor.fetchall()
    if len(items) == 0: print("No items.")
    for item in items:
        print(item)
    input("Press Enter to continue...")

# Calculate points at end of game
def get_results():
    print("Everyone is a winner or something (not implemented)")