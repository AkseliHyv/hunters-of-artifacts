from sqlConnection import *
from itemDictionary import *
import random

def legendary_event_handler(player, data, moves_taken):
    roll = random.randint(1,5)

    if roll == 1:
        #Ancient vault
        print("You discover an ancient vault deep underground.\nThe vault door has a symbol of some sort of ancient device.")
        choice = None
        while choice not in ("yes", "no"):
            if choice is not None: print("Invalid input.\n")
            print("Do you want to try to open the vault? (yes/no)")
            choice = input().lower()
        if choice == "yes":
            outcome = random.random()
            if outcome < 0.5:
                print("\nYou are able to partially open the vault.\nYou find 1500€ hidden inside.")
                player['co2_budget'] += 1500
            elif outcome < 0.75:
                print("\nYou managed to open the vault fully.\nYou find a Finnicky Teleporter inside along with 2500€.")
                player['co2_budget'] += 2500
                cursor.execute("INSERT INTO item (name, player_id, rarity) VALUES (%s, %s, %s)",
                               ("Finnicky Teleporter", player["id"], item_dictionary["Finnicky Teleporter"]["rarity"]))
            else:
                print("\nYou are not able to open the vault.")
        else:
            print("\nYou decide to leave the vault for someone else")

    elif roll == 2:
        #Locked briefcase
        print("You come come across a locked briefcase that looks valuable.")
        choice = None
        while choice not in ("yes", "no"):
            if choice is not None: print("Invalid input.\n")
            print("Do you want to try to open the briefcase? (yes/no)")
            choice = input().lower()
        if choice == "yes":
            outcome = random.random()
            if outcome < 0.6:
                print("\nYou manage to open the briefcase and take the 2764€ inside.")
                player['co2_budget'] += 2764
            elif outcome < 0.80:
                print("\nYou can't open the briefcase, but luckily no one caught you")
            else:
                print("\nYou are not able to open the briefcase.\nSecurity catches you in the act and fines you 500€.")
                player['co2_budget'] -= 500
        else:
            print("\nYou decide not to mess with the briefcase.")

    elif roll == 3:
        #Data Vault
        print("You find a high-security server room still powered deep underground.")
        choice = None
        while choice not in ("yes", "no"):
            if choice is not None: print("Invalid input.\n")
            print("Do you want to try to hack the data vault? (yes/no)")
            choice = input().lower()
        if choice == "yes":
            outcome = random.random()
            if outcome < 0.4:
                print("\nYou breach the firewall and transfer 3000€ worth of credits before it locks down.")
                player['co2_budget'] += 3000
            elif outcome < 0.7:
                print("\nYou download corrupted data worth 1000€.")
                player['co2_budget'] += 1000
            else:
                print("\nThe system trips a silent alarm.\nYou lose 500€ in emergency lockdown fees.")
                player['co2_budget'] -= 500
        else:
            print("\nYou walk away, leaving the server untouched.")

    elif roll == 4:
        #Abandoned Space Pod
        print("You find a half-buried escape pod in a scrapyard, its lights still flickering faintly.")
        choice = None
        while choice not in ("yes", "no"):
            if choice is not None: print("Invalid input.\n")
            print("Do you want to investigate the pod? (yes/no)")
            choice = input().lower()
        if choice == "yes":
            outcome = random.random()
            if outcome < 0.45:
                print("\nYou salvage valuable tech parts worth 2000€.")
                player['co2_budget'] += 2000
            elif outcome < 0.8:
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
                    print("\nYou find 5000€ inside.")
                    player['co2_budget'] += 5000
                else:
                    artifact = random.choice(artifacts)
                    print(f"\nGained the artifact '{artifact}'.")
                    cursor.execute("INSERT INTO item (name, player_id, rarity) VALUES (%s, %s, %s)",
                                   (artifact, player["id"], item_dictionary[artifact]["rarity"]))
            else:
                print("\nThe pod explodes and you gain nothing.")
        else:
            print("\nYou leave the pod alone.")

    elif roll == 5:
        #Time Capsule
        print("You uncover a sealed time capsule marked 'Open in 2200'.")
        choice = None
        while choice not in ("yes", "no"):
            if choice is not None: print("Invalid input.\n")
            print("Do you want to open the time capsule? (yes/no)")
            choice = input().lower()
        if choice == "yes":
            outcome = random.random()
            if outcome < 0.45:
                print("\nInside, you find old cash worth 2500€ today.")
                player['co2_budget'] += 2500
            elif outcome < 0.8:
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
                    print("\nYou find 5000€ inside.")
                    player['co2_budget'] += 5000
                else:
                    artifact = random.choice(artifacts)
                    print(f"\nGained the artifact '{artifact}'.")
                    cursor.execute("INSERT INTO item (name, player_id, rarity) VALUES (%s, %s, %s)",
                                   (artifact, player["id"], item_dictionary[artifact]["rarity"]))
            else:
                print("\nYou crack the seal, but there is nothing inside.")
        else:
            print("\nYou leave the capsule undisturbed.")

    player['co2_budget'] = round(player['co2_budget'], 2)
    input("Press Enter to continue...")
    return moves_taken