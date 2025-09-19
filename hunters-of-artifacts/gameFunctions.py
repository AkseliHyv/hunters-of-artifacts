from sqlConnection import *
from classes import *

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
    # Get player and game data
    cursor.execute("SELECT * FROM game")
    player_data = [list(row) for row in cursor.fetchall()]
    cursor.execute("SELECT * FROM game_information")
    game_data = [list(row) for row in cursor.fetchall()]

    # Turn into object
    data = Data(player_data, game_data)

    return data

# Update game state to db
def update_game_data(data):
    for player in data.player_data:
        cursor.execute("UPDATE game SET co2_consumed = %s, co2_budget = %s, location = %s WHERE id = %s",
                       (player[1], player[2], player[3], player[0]))

    cursor.execute("UPDATE game_information SET round = %s", (data.game_data[0][0],))

# Handle player turn option selection
def handle_choice(player_choice, player):
    choice = None

    if player_choice == "1":
        print(f"Location: {player[3]}\nMoney: ${player[2]}\nTravelled: {player[1]}km\n")
        return 0
    elif player_choice == "2":
        print("2")
        return 1
    elif player_choice == "3":
        print("3")
        return 1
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
    cursor.execute("SELECT name, count(*) FROM item WHERE player_id = %s GROUP BY name", (player[0],))
    items = cursor.fetchall()
    if len(items) == 0: print("No items.")
    for item in items:
        print(item)
    print("\n")

# Calculate points at end of game
def get_results():
    print("Everyone is a winner or something (not implemented)")