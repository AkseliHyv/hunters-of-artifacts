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
            while option is None or (option != "1" and option != "2" and option != "3"):
                if option is not None: print("Invalid option, please type 1, 2, or 3")
                option = input("Existing game data found. Continue or start a new game?\n1 - Continue\n2 - Start a new game\n3 - Quit\n")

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

        # Create new table if it does not exist yet
        cursor.execute("CREATE TABLE IF NOT EXISTS game_information (round int, max_round int)")

        # Update game data to default, or create game data if none exists
        cursor.execute("SELECT * FROM game_information")
        data = cursor.fetchall()
        if len(data) == 0:
            cursor.execute("INSERT INTO game_information (round, max_round) VALUES (%s, %s)", (1, round_amount))
        else: cursor.execute("UPDATE game_information SET round = 1, max_round = %s", (round_amount,))

        # Create new data
        i = -1
        for player in players:
            i = i + 1
            cursor.execute(
                "INSERT INTO game(id, location, screen_name) VALUES (%s, %s, %s)",
                (i, "EFHK", player)
            )

        finished = True

# Used to fetch game info
def get_game_data():
    # Get player and game data
    cursor.execute("SELECT * FROM game")
    player_data = cursor.fetchall()
    cursor.execute("SELECT * FROM game_information")
    game_data = cursor.fetchall()

    # Turn into object
    data = Data(player_data, game_data)

    return data