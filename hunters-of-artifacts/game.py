from gameFunctions import *

# --- Initialization ---
game_initialization()
data = get_game_data()
game_ended = False

# --- Main Game Loop ---
while not game_ended:
    print(f"----- ROUND {data.game_data['round']} / {data.game_data['max_round']} -----")

    # Iterate over players, starting at the one whose turn it is
    for player in data.player_data:
        if int(player["id"]) != int(data.game_data["player_turn"]):
            continue  # Skip until we reach the correct player

        # Player’s turn loop
        while data.game_data["moves"] > 0:
            print(
                f"\n{player['screen_name']}'s turn "
                f"({data.game_data['moves']} moves left):\n"
                " 1 - Info\n"
                " 2 - Explore\n"
                " 3 - Travel\n"
                " 4 - Items\n"
                " 5 - Quit Game"
            )

            choice = None
            while choice not in {"1", "2", "3", "4", "5"}:
                choice = input("\nChoose an action: ").strip()

            data.game_data["moves"] -= handle_choice(choice, player)
            update_game_data(data)

        # Set next player's turn (wrap around if last player)
        next_id = (int(player["id"]) + 1) % len(data.player_data)
        data.game_data.update({"player_turn": next_id, "moves": 2})

    # --- End of Round Updates ---
    data.game_data["round"] += 1
    update_items(data.player_data)
    update_game_data(data)

    # Check for end condition
    if data.game_data["round"] > data.game_data["max_round"]:
        print("Game Over")
        get_results()
        game_ended = True
