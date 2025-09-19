import mysql.connector
from sqlConnection import *

# Use this before launching game
cursor.execute("CREATE TABLE IF NOT EXISTS game_information (round INT NOT NULL, max_round INT NOT NULL)")
cursor.execute("DELETE FROM game_information")
cursor.execute("INSERT INTO game_information (round, max_round) VALUES (1, 1)")

cursor.execute("CREATE TABLE IF NOT EXISTS item (id INT AUTO_INCREMENT PRIMARY KEY, name VARCHAR(255) NOT NULL, player_id VARCHAR(40))")
# Stupid error that is fixed with this
cursor.execute("ALTER TABLE item MODIFY player_id VARCHAR(40) CHARACTER SET latin1 COLLATE latin1_swedish_ci")
try:
    cursor.execute("ALTER TABLE item ADD CONSTRAINT fk_item_player FOREIGN KEY (player_id) REFERENCES game(id)")
except mysql.connector.Error as error:
    print("Constraint already exists. Moving on.")
    print(error)