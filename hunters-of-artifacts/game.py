from gameFunctions import *

# Ensure game data exists when entering application
game_initialization()
data = get_game_data()
game_ended = False

# Main game
while not game_ended:
    print(f"----- ROUND {data.game_data[0][0]} / {data.game_data[0][1]} -----")

    for player in data.player_data:
        moves = 2

        choice = None
        while moves != 0:
            choice = None
            print(f"\n{player[4]}'s turn ({moves} moves left):\n 1 - Info\n 2 - Explore\n 3 - Travel\n 4 - Items\n 5 - Quit Game")
            while choice is None or choice not in ("1", "2", "3", "4", "5"):
                choice = input()
                print("")
            moves = moves - handle_choice(choice, player)

        # Remove one round from each active item of player, removing if reaches 0
        print("Active item duration lessening functionality")

    data.game_data[0][0] = data.game_data[0][0] + 1

    # Update game state after round
    update_game_data(data)

    if data.game_data[0][0] > data.game_data[0][1]:
        print("Game Over")
        get_results()
        game_ended = True