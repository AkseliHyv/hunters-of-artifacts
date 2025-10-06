from sqlConnection import *
from itemDictionary import *

# Type: Unusable
def extra_ticket_check(price, distance, player):
    # Check if player has extra ticket
    cursor.execute("SELECT name, id FROM item WHERE player_id = %s", (player["id"],))
    for item in cursor.fetchall():
        if item[0] == "Extra Ticket":
            print(f"\nDistance of flight: {distance}km")

            if distance > 2500: # 2500 is placeholder for now
                print("Distance of flight is too high to use extra ticket.")
                return price

            print("You have an extra ticket, do you want to use it? (y/n)")
            print(f"Extra Ticket: {item_dictionary['Extra Ticket']['description']}")

            # Ask player if they want to use it
            choice = None
            while choice not in {"y", "n", "yes", "no"}:
                if choice is not None: print("Invalid choice.")
                choice = input("")

            if choice == "n" or choice == "no": # Dont use
                # Return price
                return price
            else:
                # Remove ticket from items
                cursor.execute("DELETE FROM item WHERE id = %s", (item[1],))
                # Set price to new price
                return 0

    # No item found
    return price