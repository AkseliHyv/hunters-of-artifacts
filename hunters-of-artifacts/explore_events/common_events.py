from sqlConnection import *
from itemDictionary import *
import random

def common_event_handler(player, data, moves_taken):
    roll = random.randint(1, 8)

    if roll == 1:
        # Hidden Terminal Pass encounter
        choice = None
        while choice not in ("yes", "no"):
            if choice is not None: print("Invalid input.\n")
            print("You spot a suspicious terminal in the corner. Attempt you hack it? (yes/no)")
            choice = input().lower()

        if choice == "yes":
            if random.random() < 0.75:  # 75% chance of success
                for i in range(2):
                    cursor.execute("INSERT INTO item (name, player_id, rarity) VALUES (%s, %s, %s)", ("Hidden Terminal Pass", player["id"], item_dictionary["Hidden Terminal Pass"]["rarity"]))
                print("\nSuccess! You obtained some Hidden Terminal Passes!")
            else:
                if random.random() < 0.5:
                    print("\nFailed the hack.")
                else:
                    print("\nYou were stopped by security! You were detained for the rest of the turn.")
                    moves_taken = 1000 # Ridiculous return amount to ensure moves go to 0 or under
        else:
            print("\nYou decided to leave the terminal alone.")

    elif roll == 2:
        # Cash on the floor encounter
        choice = None
        while choice not in ("yes", "no"):
            if choice is not None: print("Invalid input.\n")
            print("You find some cash scattered on the floor. Pick it up? (yes/no)")
            choice = input().lower()

        if choice == "yes":
            if random.random() < 0.5:
                amount = random.choice([350, 400])
                print(f"\nYou picked up {amount}€!")
            elif random.random() < 0.8:
                amount = random.choice([150, 200])
                print(f"\nYou picked up {amount}€!")
                print(f"Among the money was a discount voucher for a flight!")
                cursor.execute("INSERT INTO item (name, player_id, rarity) VALUES (%s, %s, %s)", ("Discount Voucher", player["id"], item_dictionary["Discount Voucher"]["rarity"]))
            else:
                amount = -100
                print("\nThe original owner of the money showed up and accused you of stealing!\nYou were fined 100€")

            player['co2_budget'] += amount
        else:
            print("\nYou ignored the cash and walked away.")

    elif roll == 3:
        # Risky stash encounter
        choice = None
        while choice not in ("yes", "no"):
            if choice is not None: print("Invalid input.\n")
            print("A sealed package sits on a bench. Open it? (yes/no)")
            choice = input().lower()

        if choice == "yes":
            outcome = random.random()
            if outcome < 0.95:
                print(f"\nYou found 400€ inside!")
                player['co2_budget'] += 400
            else:
                cursor.execute("INSERT INTO item (name, player_id, rarity) VALUES (%s, %s, %s)", ("Suspicious Package", player["id"], item_dictionary["Suspicious Package"]["rarity"]))
                print("\nAs you reach for the package, you\nfeel an overwhelming desire to hold onto it.")
                print("\nYou take the package.")
        else:
            print("\nYou leave the package untouched.")

    elif roll == 4:
        # Energy Drink vendor encounter
        choice = None
        while choice not in ("yes", "no"):
            if choice is not None: print("Invalid input.\n")
            print("A vendor offers an Energy Drink for 400€. Buy it? (yes/no)")
            choice = input().lower()

        if choice == "yes":
            if player['co2_budget'] >= 400:
                player['co2_budget'] -= 400
                cursor.execute("INSERT INTO item (name, player_id, rarity) VALUES (%s, %s, %s)",
                               ("Energy Drink", player["id"], item_dictionary["Energy Drink"]["rarity"]))
                print("\nYou bought an Energy Drink.")
            else:
                print("\nYou don't have enough money to buy it.")
        else:
            print("\nYou decline the offer.")

    elif roll == 5:
        # Gambling man encounter
        choice = None
        while choice not in ("yes", "no"):
            if choice is not None: print("Invalid input.\n")
            print("A strange man wants to gamble with you. Do you accept (yes/no)")
            choice = input().lower()

        if choice == "yes":
            print(f"You have {player['co2_budget']}€")
            while True:
                print("\nHow much do you want to gamble?")
                gamble_amount = input().replace("€","")
                try:
                    gamble_amount = int(gamble_amount)
                    break
                except ValueError:
                    print("You didn't enter a number, try again.")
                    continue
            if player['co2_budget'] >= gamble_amount:
                print(f"Are you sure you want to gamble {gamble_amount}€? (yes/no)")
                choice = input().lower()
                if choice == "yes":
                    gamble_chance = random.randint(1, 100)
                    if gamble_chance <= 70:
                        gamble_amount = gamble_amount * 2
                        print(f"\nYou won {gamble_amount}€!")
                        player['co2_budget'] += gamble_amount
                    else:
                        print(f"\nYou lost {gamble_amount}€!")
                        player['co2_budget'] -= gamble_amount
                else:
                    print("You decline the offer.")
            else:
                print("\nYou don't have enough money to gamble.")
        else:
            print("\nYou decline the offer.")

    elif roll == 6:
        # Broken ATM
        choice = None
        while choice not in ("yes", "no"):
            if choice is not None: print("Invalid input.\n")
            print("You found a broken ATM. Do you want to try to get money from it? (yes/no)")
            choice = input().lower()

        if choice == "yes":
            chance = random.randint(1, 100)
            if chance <= 70:
                print("You successfully managed to steal 500€ from it")
                player['co2_budget'] += 500
            else:
                print("Security caught you trying to steal money from the ATM, you have to pay a 300€ fine.")
                if player['co2_budget'] >= 300:
                    print("You paid the 300€ fine")
                    player['co2_budget'] -= 300
                else:
                    print("You don't have enough money to pay the fine, so the security let you go.")
        else:
            print("\nYou decide not to steal money from the ATM.")

    elif roll == 7:
        # Street Musician encounter
        choice = None
        while choice not in ("yes", "no"):
            if choice is not None: print("Invalid input.\n")
            print("You see a street musician playing lively tunes. Tip them 200€? (yes/no)")
            choice = input().lower()

        if choice == "yes":
            if player['co2_budget'] >= 200:
                player['co2_budget'] -= 200
                if random.random() < 0.3:
                    print("\nThe musician thanks you and hands you a discount voucher in return.")
                    cursor.execute("INSERT INTO item (name, player_id, rarity) VALUES (%s, %s, %s)",
                                   ("Discount Voucher", player["id"], item_dictionary["Discount Voucher"]["rarity"]))
                else:
                    print("\nThe musician smiles and plays a song for you.")
            else:
                print("\nYou don't have enough money to tip.")
        else:
            print("\nYou walk past, ignoring the performance.")

    elif roll == 8:
        # Broken Vending Machine encounter
        choice = None
        while choice not in ("yes", "no"):
            if choice is not None: print("Invalid input.\n")
            print("You see a broken wending machine. Check it out? (yes/no)")
            choice = input().lower()

        if choice == "yes":
            chance = random.randint(1, 100)
            if chance <= 60:
                print("\nYou collect 250€ from the malfunctioning machine.")
                player['co2_budget'] += 250
            elif chance <= 90:
                print("\nYou trigger a repair alert and flee empty-handed.")
            else:
                print("\nThe machine dispenses an energy drink.")
                cursor.execute("INSERT INTO item (name, player_id, rarity) VALUES (%s, %s, %s)",
                               ("Energy Drink", player["id"], item_dictionary["Energy Drink"]["rarity"]))
        else:
            print("\nYou ignore the broken vending machine.")

    player['co2_budget'] = round(player['co2_budget'], 2)
    input("Press enter to continue...")
    return moves_taken
