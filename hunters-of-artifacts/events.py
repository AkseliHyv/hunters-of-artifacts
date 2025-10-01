from sqlConnection import *
#Events 1-4 are Weather events which take place before travel(or during it idk)
name_placeholder = {
    "event1": [1.15, "description"],
    "event2": [1.30, "description"],
    "event3": [0.85, "description"],
    "event4": [0.60, "description"]
}
def event1(flight_cost):
    #Thunderstorm
    #it cost 15% more to travel for the player
    return flight_cost*1.15

def event2(flight_cost):
    #Snow storm
    #It cost 25% more to travel for the player
    return flight_cost*1.25

def event3(flight_cost):
    #Gloabl bad weather
    #It cost 15% more to travel for all players
    return flight_cost*1.15

def event4(flight_cost):
    # Global good weather
    # Flight cost is reduced by 15% for all players
    return flight_cost*0.85

price = 100
import random
chance = random.randint(0,100)
if chance > 15:
    what_event_type = 1#random.randint(1,4)
    if what_event_type == 1:
        what_event = random.randint(1,4)
        price_modifier = name_placeholder[f"event{what_event}"][0]
        event_price = price * price_modifier
        print(event_price)

item = "yurp"
#Travel events that do something or yup
def travel_event(items, player):
    while "placeholder" not in items:
        print("You get stopped by airport security.")
        print(f"Do you want to:\n 1 - Try to run.\n 2 - Let them search you.\n 3 - Bribe them.")
        choice = input("Enter your choice: ")
        if choice == "1":
            chance = random.randint(1, 100)
            if chance < 50:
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

travel_event(item, "Heini")