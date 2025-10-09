import mysql.connector
from sqlConnection import *

# Drop tables if they exist
cursor.execute("DROP TABLE IF EXISTS active_effect")
cursor.execute("DROP TABLE IF EXISTS active_item")
cursor.execute("DROP TABLE IF EXISTS item")
cursor.execute("DROP TABLE IF EXISTS game_information")
cursor.execute("DROP TABLE IF EXISTS goal_reached")
cursor.execute("DROP TABLE IF EXISTS goal")

# Delete existing data
cursor.execute("DELETE FROM game")

# Create game_information table
cursor.execute("""
CREATE TABLE game_information (
    round INT NOT NULL,
    max_round INT NOT NULL,
    player_turn INT,
    moves INT,
    modifier INT
)
""")

# Insert default values
cursor.execute("INSERT INTO game_information (round, max_round) VALUES (1, 1)")

# Create item table
cursor.execute("""
CREATE TABLE item (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    player_id VARCHAR(40) NOT NULL,
    rarity VARCHAR(255) NOT NULL
)
""")
# Fix charset/collation for player_id
cursor.execute("ALTER TABLE item MODIFY player_id VARCHAR(40) CHARACTER SET latin1 COLLATE latin1_swedish_ci")

# Create active_effect table
cursor.execute("""
CREATE TABLE active_effect (
    id INT AUTO_INCREMENT PRIMARY KEY,
    effect_name VARCHAR(40),
    player_id VARCHAR(40),
    duration INT
)
""")
cursor.execute("ALTER TABLE active_effect MODIFY player_id VARCHAR(40) CHARACTER SET latin1 COLLATE latin1_swedish_ci")

# Add foreign key constraints
cursor.execute("""
ALTER TABLE item
ADD CONSTRAINT fk_item_player FOREIGN KEY (player_id) REFERENCES game(id)
""")
cursor.execute("""
ALTER TABLE active_effect
ADD CONSTRAINT fk_activeeffect_player FOREIGN KEY (player_id) REFERENCES game(id)
""")
