from gameFunctions import *

# Main game
game_ended = False
while not game_ended:
    # Ensure game data exists after function end
    game_initialization()

    # Fetch game data
    data = get_game_data()
    print(data.player_data)
    print(data.game_data)

    game_ended = True