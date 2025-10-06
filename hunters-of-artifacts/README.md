# Current Implementations
- Travelling mechanics
  - Player can travel to different airports
- Items
  - 3 different items with unique effects:
    - Extra Ticket: Lets you move for free if the distance of travel would be less or equal to 2500km
    - Player Locator: Can be used to reveal any player's location once
    - Magical Stopwatch: Can be used to gain an extra move for the next 3 turns

# TODO
- Exploration mechanics
  - Explore in your current location, and activate random events that can give or make you lose money, get items, etc
- Travelling events and suggestions
  - Travelling activates a travel event, an unique event separate from a locations own events
  - Player should get recommendations on where to travel, as not everyone knows ICAO-codes from memory
- Fixes
  - Current implementation of distance tracking is incorrect.
  - Currently travelling is too cheap, it should have a slight curve in price (further you go, exponentially more expensive to travel)

# Notes
You need to have an .env file in game's root directory. Here is what .env file should look like:

```
user=root
password=password
```
