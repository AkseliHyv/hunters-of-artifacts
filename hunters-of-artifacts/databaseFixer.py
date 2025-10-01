import mysql.connector
from sqlConnection import *

# Stores the current round, maximum rounds and whose turn it is
cursor.execute("""
CREATE TABLE IF NOT EXISTS game_information (
    round INT NOT NULL,
    max_round INT NOT NULL
)
""")

# Reset table to default values
cursor.execute("DELETE FROM game_information")
cursor.execute("INSERT INTO game_information (round, max_round) VALUES (1, 1)")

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

# Stores items currently active for each player, including duration
cursor.execute("""
CREATE TABLE IF NOT EXISTS active_item (
    id INT AUTO_INCREMENT PRIMARY KEY,
    item_id INT,
    player_id VARCHAR(40),
    duration INT
)
""")

# Fix charset/collation for active_item
cursor.execute("ALTER TABLE active_item MODIFY item_id VARCHAR(40) CHARACTER SET latin1 COLLATE latin1_swedish_ci")

# Fix charset/collation for player_id
cursor.execute("ALTER TABLE active_item MODIFY player_id VARCHAR(40) CHARACTER SET latin1 COLLATE latin1_swedish_ci")

# Add foreign key linking player_id to game table
try:
    cursor.execute("""
    ALTER TABLE active_item
    ADD CONSTRAINT fk_activeitem_item FOREIGN KEY (item_id) REFERENCES item(id)
    """)
except mysql.connector.Error:
    print("Constraint already exists. Moving on.")
try:
    cursor.execute("""
    ALTER TABLE active_item
    ADD CONSTRAINT fk_activeitem_player FOREIGN KEY (player_id) REFERENCES game(id)
    """)
except mysql.connector.Error:
    print("Constraint already exists. Moving on.")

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
