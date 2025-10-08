import os
from gameFunctions import *
from itemFunctions import *

# --- Initialization ---
os.system('cls' if os.name == 'nt' else 'clear')
game_initialization()
data = get_game_data()
game_ended = False

# --- Main Game Loop ---
while not game_ended:

    # Check for end condition
    if data['game_data']["round"] > data['game_data']["max_round"]:
        os.system('cls' if os.name == 'nt' else 'clear')
        print("Game Over")
        input("Press Enter to continue...")
        game_ended = True
        get_results(data)
        game_ended = True

    # Iterate over players, starting at the one whose turn it is
    for player in data["player_data"]:
        if int(player["id"]) != int(data['game_data']["player_turn"]):
            continue  # Skip until we reach the correct player

        os.system('cls' if os.name == 'nt' else 'clear')
        print(f"----- ROUND {data['game_data']['round']} / {data['game_data']['max_round']} -----")

        # Player’s turn loop
        while data['game_data']["moves"] > 0:
            print(
                f"\n{player['screen_name']}'s turn "
                f"({data['game_data']['moves']} moves left):\n"
                "1. Info\n"
                "2. Explore\n"
                "3. Travel\n"
                "4. Items\n"
                "5. Quit Game"
            )

            choice = None
            while choice not in {"1", "2", "3", "4", "5"}:
                choice = input("\nChoose an action: ")

            data['game_data']["moves"] -= handle_choice(choice, player, data)
            update_game_data(data)

        # Set next player's turn (wrap around if last player)
        next_id = (int(player["id"]) + 1) % len(data['player_data'])
        moves = 2

        # Check for Magical Stopwatch
        cursor.execute("SELECT effect_name FROM active_effect WHERE player_id = %s", (next_id,))
        for effect in cursor.fetchall():
            if effect[0] == "Magical Stopwatch":
                moves += 1
                break

        data["game_data"]["player_turn"] = next_id
        data["game_data"]["moves"] = moves

    # --- End of Round Updates ---
    data['game_data']["round"] += 1
    update_effects(data['player_data'])
    update_game_data(data)