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

    # Iterate over players, starting at the one whose turn it is
    for player in data["player_data"]:
        if int(player["id"]) != int(data['game_data']["player_turn"]):
            continue  # Skip until we reach the correct player

        os.system('cls' if os.name == 'nt' else 'clear')
        print(f"----- ROUND {data['game_data']['round']} / {data['game_data']['max_round']} -----")
        shop_text = ("5. Shop" if data["game_data"]["round"] > data["game_data"]["max_round"] // 2 else
                    "5. Shop (unlocked!)" if data["game_data"]["round"] == data["game_data"]["max_round"] // 2
                    else "5. Shop (locked)")

        # Player’s turn loop
        while data['game_data']["moves"] > 0:
            steal_text = ("\n6. Steal" if can_steal(player) else
                          "")
            print(
                f"\n{player['screen_name']}'s turn "
                f"({data['game_data']['moves']} moves left):\n"
                "1. Info\n"
                "2. Explore\n"
                "3. Travel\n"
                "4. Items\n"
                f"{shop_text}{steal_text}\n"
                "9. Quit Game"
            )

            choice = None
            while choice not in {"1", "2", "3", "4", "5", "6", "9"}:
                choice = input("\nChoose an action: ")

            data['game_data']["moves"] -= handle_choice(choice, player, data)
            update_game_data(data)

        # Set next player's turn (wrap around if last player)
        next_player = data['player_data'][(int(player["id"]) + 1) % len(data['player_data'])]
        moves = initialize_player_turn(next_player)

        data["game_data"]["player_turn"] = next_player["id"]
        data["game_data"]["moves"] = moves

    # --- End of Round Updates ---
    data['game_data']["round"] += 1
    update_effects(data['player_data'])
    update_game_data(data)