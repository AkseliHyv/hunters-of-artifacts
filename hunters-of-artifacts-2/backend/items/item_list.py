from backend.game_classes import *
from backend.items.item_functions import *

hidden_terminal_pass = Item(
      'Hidden Terminal Pass',
      'Your next explore this turn costs no moves.',
      True,
      1,
      'common',
      item_func,
)

energy_drink = Item(
      'Energy Drink',
      'Gain +1 move this turn.',
      True,
      0,
      'common',
      energy_drink_func,
)

discount_voucher = Item(
      'Discount Voucher',
      'Flights cost 20% less this turn. Each use adds 1 turn.',
      True,
      1,
      'common',
      item_func,
)

extra_ticket = Item(
      'Extra Ticket',
      'Your next flight under 1000 km this turn is free.',
      True,
      1,
      'rare',
      item_func,
)

gamblers_lucky_coin = Item(
      "Gambler's Lucky Coin",
      '50% chance to gain +1 move for 3 turns, 50% chance to lose 1 move for 2 turns. Each use adds to the duration.',
      True,
      0,
      'rare',
      gambler_coin_func,
)

#player_locator = Item(
      #'Player Locator',
      #'Reveals where one other player is.',
      #True,
      #0,
      #'epic',
      #item_func,
#)

magical_stopwatch = Item(
      'Magical Stopwatch',
      'Gain +1 move this turn and on your next 2 turns. Each use adds 2 turns.',
      True,
      2,
      'epic',
      magical_stopwatch_func,
)

finnicky_teleporter = Item(
      'Finnicky Teleporter',
      'Your next flight this turn is free, no matter the distance.',
      True,
      1,
      'legendary',
      item_func,
)

suspicious_package = Item(
      'Suspicious Package',
      'You feel an urge to hold onto it, but no desire to open it. Usage unknown.',
      False,
      0,
      'legendary',
      item_func,
)

air_barons_ledger = Item(
      "The Air Baron's Ledger",
      'All your flights cost 20% less. Legendary artifact.',
      False,
      0,
      'artifact',
      item_func,
)

chrono_locket = Item(
      'Chrono Locket',
      'Gain +1 move every turn. Legendary artifact.',
      False,
      0,
      'artifact',
      item_func,
)

vault_of_infinite_wealth = Item(
      'Vault of Infinite Wealth',
      'Gain 750 € every turn. Legendary artifact.',
      False,
      0,
      'artifact',
      item_func,
)

prism_of_possibilities = Item(
      'Prism of Possibilities',
      'Gain +3 luck. Legendary artifact.',
      False,
      0,
      'artifact',
      item_func,
)

item_list = [
      hidden_terminal_pass,
      discount_voucher,
      energy_drink,
      extra_ticket,
      gamblers_lucky_coin,
      magical_stopwatch,
      finnicky_teleporter,
      suspicious_package,
      air_barons_ledger,
      chrono_locket,
      vault_of_infinite_wealth,
      prism_of_possibilities,
]