from sqlConnection import *
from itemDictionary import *
import random

def legendary_event_handler(player, data, moves_taken):
    roll = random.randint(1,2)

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
                print("\nYou manage to open the briefcase and take the 1000€ inside.")
                player['co2_budget'] += 1000
            elif outcome < 0.80:
                print("\nYou can't open the briefcase, but luckily no one caught you")
            else:
                print("\nYou are not able to open the briefcase.\nSecurity catches you in the act and fines you 500€.")
                player['co2_budget'] -= 500
        else:
            print("\nYou decide not to mess with the briefcase.")











    input("Press Enter to continue...")
    return moves_taken