from sqlConnection import *
import random

item = "yurp"
#Travel events that do something or yup
def travel_event(items, player):
    while "placeholder" not in items:
        print("You get stopped by airport security.")
        print(f"Do you want to:\n 1 - Try to run.\n 2 - Let them search you.\n 3 - Bribe them.")
        choice = input("Enter your choice: ")
        if choice == "1":
            chance = random.randint(1, 100)
            if chance <= 50:
                print("You got caught by security, you get jailed for 1 turn")
                jailed_effect = True
                return jailed_effect
            else:
                print("You escaped security succesfully")
                return
        elif choice == "2":
            print("You let them search you.")
            if items == True:
                print("Security caught you with contraband items, they will take them.")
                #placeholder
                #delete item from player
            else:
                print("You did not have anything on you, they let you pass")
                return
        if choice == "3":
            print("The bribe is 500")
            price = 500
            if player[2] >= price:
                bribe_choice =input(print("You can afford the bribe, do you want to bribe them: (Yes or No)"))
                if bribe_choice == "Yes":
                    cursor.execute("SELECT co2_budget FROM game WHERE id = %s", (player[0],))
                    balance = int(cursor.fetchone()[2])
                    cursor.execute("""
                    UPDATE game SET co2_budget = %s WHERE id = %s
                    """,
                    (balance - price, player[0],))
                    return
                elif bribe_choice == "No":
                    choice = 2
                else:
                    print("Input error")

travel_event(item, player)