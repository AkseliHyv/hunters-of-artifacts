from sqlConnection import *
from itemDictionary import *
import random

def epic_event_handler(player, data, moves_taken):
    roll = random.randint(1, 4)

    if roll == 1:
        # The Auction encounter
        print("You stumble upon an underground auction.\nA small crowd is bidding on unknown items.")
        choice = None
        while choice not in ("yes", "no"):
            if choice is not None: print("Invalid input.\n")
            print("Bid 1000€ on a mysterious item? (yes/no)")
            choice = input().lower()

        if choice == "yes":
            if player['co2_budget'] >= 1000:
                outcome = random.random()
                if outcome < 0.7:
                    player['co2_budget'] -= 1000
                    print("\nYou win the bid: it’s a Magical Stopwatch.")
                    cursor.execute("INSERT INTO item (name, player_id, rarity) VALUES (%s, %s, %s)",
                                   ("Magical Stopwatch", player["id"], item_dictionary["Magical Stopwatch"]["rarity"]))
                elif outcome < 0.95:
                    print("\nYou lose the bid.")
                else:
                    player['co2_budget'] -= 1000
                    print("\nYou win the bid, but the item turns out to be an empty energy drink can. Worthless.")
            else:
                print("\nYou don’t have enough money to participate.")
        else:
            print("\nYou leave before anyone notices you.")

    elif roll == 2:
        # The Terminal of Faces encounter
        print("You pass by an old terminal displaying flight data and traveller information.")
        choice = None
        while choice not in ("yes", "no"):
            if choice is not None: print("Invalid input.\n")
            print("Investigate the terminal? (yes/no)")
            choice = input().lower()

        if choice == "yes":
            outcome = random.random()
            if outcome < 0.5:
                print("\nYou find some useful information, and decide to take copies of it.")
                cursor.execute("INSERT INTO item (name, player_id, rarity) VALUES (%s, %s, %s)",
                               ("Player Locator", player["id"], item_dictionary["Player Locator"]["rarity"]))
            else:
                print("\nThe terminal is confusing and complicated, and give up after wasting a frustrating amount of time on it.")
                moves_taken = 1
        else:
            print("\nYou decide to just walk away.")

    elif roll == 3:
        # Forgotten Locker encounter
        print("You come across a locked, dusty locker that seems like it hasn't been opened in years.")
        choice = None
        while choice not in ("yes", "no"):
            if choice is not None: print("Invalid input.\n")
            print("Try to open it? (yes/no)")
            choice = input().lower()

        if choice == "yes":
            outcome = random.random()
            if outcome < 0.4:
                print("\nInside, you find a Magical Stopwatch.")
                cursor.execute("INSERT INTO item (name, player_id, rarity) VALUES (%s, %s, %s)",
                               ("Magical Stopwatch", player["id"], item_dictionary["Magical Stopwatch"]["rarity"]))
            elif outcome < 0.8:
                amount = random.choice([800, 1200])
                print(f"\nYou find an envelope filled with {amount}€.")
                player['co2_budget'] += amount
            else:
                print("\nSomething from inside the locker jumps out at you, knocking you unconcious.\nWhen you wake up, hours have passed.")
                moves_taken = 2
        else:
            print("\nYou presume the locker has been untouched for a reason, and leave it alone.")

    elif roll == 4:
        # Suspicious Individual encounter
        print("As you walk past an alley, a shady individual calls out to you.")
        choice = None
        while choice not in ("yes", "no"):
            if choice is not None: print("Invalid input.\n")
            print("Approach him? (yes/no)")
            choice = input().lower()

        if choice == "yes":
            outcome = random.random()
            if outcome < 0.7:
                cursor.execute("SELECT count(*) FROM item WHERE player_id = %s and name = 'Suspicious Package'", (player["id"],))
                response = cursor.fetchone()

                if response is not None and response[0] > 0:
                    # Get all artifacts
                    artifacts = []
                    for item_name, item_data in item_dictionary.items():
                        if item_data["rarity"] == "artifact":
                            artifacts.append(item_name)

                    cursor.execute("SELECT name FROM item WHERE rarity = 'artifact' and player_id = %s", (player["id"],))
                    response = cursor.fetchall()
                    owned_artifacts = [row[0] for row in response]

                    # Remove owned artifacts from loot pool
                    for artifact in artifacts[:]:
                        if artifact in owned_artifacts:
                            artifacts.remove(artifact)

                    if len(artifacts) == 0:
                        print("\nHe offers you a package containing 1750€ without saying a word.")
                        player["co2_budget"] += 1750
                    else:
                        print(f"\nHe notices your package, and offers an extremely precious looking item for it.")
                        artifact = random.choice(artifacts)
                        print(f"You look at the item he gave you. It's an artifact!\nGained the artifact '{artifact}'.")
                        cursor.execute("INSERT INTO item (name, player_id, rarity) VALUES (%s, %s, %s)", (artifact, player["id"], item_dictionary[artifact]["rarity"]))
                else:
                    print("\nHe offers you a package containing 1000€ without saying a word.")
                    player["co2_budget"] += 1000
            elif outcome < 0.8:
                print("\nIn a 'surprising' turn of events, he robs 500€ from you.")
                player["co2_budget"] -= 500
            else:
                print("\nHe hands you a weird, unstable looking machine. He spends time explaining the mechanics of it to you, but it takes so long that you end up falling asleep. When you wake up, alot of time has passed.")
                cursor.execute("INSERT INTO item (name, player_id, rarity) VALUES (%s, %s, %s)",
                               ("Finnicky Teleporter", player["id"], item_dictionary["Finnicky Teleporter"]["rarity"]))
                moves_taken = 1000  # skip turn
        else:
            print("\nYou ignore the man.")

    player['co2_budget'] = round(player['co2_budget'], 2)
    input("Press Enter to continue...")
    return moves_taken
