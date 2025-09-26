import mysql.connector
from sqlConnection import *

# ==========================
# GAME INFORMATION TABLE
# ==========================
# Stores the current round and maximum rounds for the game
cursor.execute("""
CREATE TABLE IF NOT EXISTS game_information (
    round INT NOT NULL,
    max_round INT NOT NULL
)
""")

# Reset table to default values
cursor.execute("DELETE FROM game_information")
cursor.execute("INSERT INTO game_information (round, max_round) VALUES (1, 1)")

# ==========================
# ITEM TABLE
# ==========================
# Stores all game items
cursor.execute("""
CREATE TABLE IF NOT EXISTS item (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    player_id VARCHAR(40) NOT NULL
)
""")

# Fix charset/collation for player_id
cursor.execute("ALTER TABLE item MODIFY player_id VARCHAR(40) CHARACTER SET latin1 COLLATE latin1_swedish_ci")

# Add foreign key linking to game table (player_id)
try:
    cursor.execute("""
    ALTER TABLE item
    ADD CONSTRAINT fk_item_player FOREIGN KEY (player_id) REFERENCES game(id)
    """)
except mysql.connector.Error:
    print("Constraint already exists. Moving on.")

# ==========================
# ACTIVE ITEM TABLE
# ==========================
# Stores items currently active for each player, including duration
cursor.execute("""
CREATE TABLE IF NOT EXISTS active_item (
    id INT AUTO_INCREMENT PRIMARY KEY,
    item_name VARCHAR(255),
    player_id VARCHAR(40),
    duration INT
)
""")

# Fix charset/collation for player_id
cursor.execute("ALTER TABLE active_item MODIFY player_id VARCHAR(40) CHARACTER SET latin1 COLLATE latin1_swedish_ci")

# Add foreign key linking player_id to game table
try:
    cursor.execute("""
    ALTER TABLE active_item
    ADD CONSTRAINT fk_activeitem_player FOREIGN KEY (player_id) REFERENCES game(id)
    """)
except mysql.connector.Error:
    print("Constraint already exists. Moving on.")

# ==========================
# ACTIVE EFFECT TABLE
# ==========================
# Stores effects currently active for each player, including duration
cursor.execute("""
CREATE TABLE IF NOT EXISTS active_effect (
    id INT AUTO_INCREMENT PRIMARY KEY,
    effect VARCHAR(40),
    player_id VARCHAR(40),
    duration INT
)
""")

# Fix charset/collation for player_id
cursor.execute("ALTER TABLE active_effect MODIFY player_id VARCHAR(40) CHARACTER SET latin1 COLLATE latin1_swedish_ci")

# Add foreign key linking player_id to game table
try:
    cursor.execute("""
    ALTER TABLE active_effect
    ADD CONSTRAINT fk_activeeffect_player FOREIGN KEY (player_id) REFERENCES game(id)
    """)
except mysql.connector.Error as error:
    print("Constraint already exists. Moving on.")
