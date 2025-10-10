from sqlConnection import *
from itemDictionary import *
import random

def rare_event_handler(player, data, moves_taken):
    roll = random.randint(1, 4)

    if roll == 1:
        # Gambler's Table encounter
        choice = None
        while choice not in ("yes", "no"):
            if choice is not None: print("Invalid input.\n")
            print("You find a hidden gambling ring. A dealer invites you to wager 400€. Do you play? (yes/no)")
            choice = input().lower()

        if choice == "yes":
            if player["co2_budget"] >= 400:
                player["co2_budget"] -= 400
                outcome = random.random()
                if outcome < 0.2:
                    print("\nYou win big: 1200€ payout!")
                    player["co2_budget"] += 1200
                elif outcome < 0.4:
                    cursor.execute("INSERT INTO item (name, player_id, rarity) VALUES (%s, %s, %s)",
                                   ("Gambler's Lucky Coin", player["id"], item_dictionary["Gambler's Lucky Coin"]["rarity"]))
                    print("\nYou didn’t win, but the dealer hands you a strange coin as a consolation prize...")
                else:
                    print("\nYou lose it all. The dealer apologizes while taking the money.")
            else:
                print("\nYou don’t have enough money to gamble.")
        else:
            print("\nYou walk away from the shady table.")

    elif roll == 2:
        # Lost ticket encounter
        choice = None
        while choice not in ("yes", "no"):
            if choice is not None: print("Invalid input.\n")
            print("You find a plane ticket lying on a bench. It’s valid for a short-distance flight.\nTake it? (yes/no)")
            choice = input().lower()

        if choice == "yes":
            if random.random() < 0.85:
                cursor.execute("INSERT INTO item (name, player_id, rarity) VALUES (%s, %s, %s)",
                               ("Extra Ticket", player["id"], item_dictionary["Extra Ticket"]["rarity"]))
                print("\nYou pocket the ticket.")
            else:
                print("\nYou take the ticket, but it turns out to be expired.")
        else:
            print("\nYou leave it. Maybe someone else will find it.")

    elif roll == 3:
        # Strange Collector encounter
        print("A strange collector approaches you.\nHe offers to buy one of your items at a 'good price.'")
        choice = None
        while choice not in ("yes", "no"):
            if choice is not None: print("Invalid input.\n")
            print("Sell one of your common items for 800€? (yes/no)")
            choice = input().lower()

        if choice == "yes":
            cursor.execute("SELECT name FROM item WHERE player_id = %s AND rarity = 'common' LIMIT 1", (player["id"],))
            item = cursor.fetchone()
            if item:
                cursor.execute("DELETE FROM item WHERE player_id = %s AND name = %s LIMIT 1", (player["id"], item[0]))

                if random.random() < 0.9:
                    player["co2_budget"] += 800
                    print(f"\nYou sold your {item[0]} for 800€.")
                else:
                    player["co2_budget"] += 250
                    print(f"\nLater on while counting the money, you notice that all except 250€ was fake money.")
            else:
                print("\nYou have no common items to sell.")
        else:
            print("\nYou decline the collector’s offer.")

    elif roll == 4:
        # Abandoned luggage encounter
        choice = None
        while choice not in ("yes", "no"):
            if choice is not None: print("Invalid input.\n")
            print("You find some unclaimed luggage at a quiet station.\nTake it? (yes/no)")
            choice = input().lower()

        if choice == "yes":
            outcome = random.random()
            if outcome < 0.6:
                amount = random.choice([600, 700, 800])
                print(f"\nInside you find {amount}€.")
                player["co2_budget"] += amount
            elif outcome < 0.8:
                print("\nThe luggage is completely empty.")
            else:
                print("\nThe luggage had some drinks in it!")
                for i in range(2):
                    cursor.execute("INSERT INTO item (name, player_id, rarity) VALUES (%s, %s, %s)",
                                   ("Energy Drink", player["id"], item_dictionary["Energy Drink"]["rarity"]))
        else:
            print("\nYou decide to leave it be.")

    player['co2_budget'] = round(player['co2_budget'], 2)
    input("Press Enter to continue...")
    return moves_taken