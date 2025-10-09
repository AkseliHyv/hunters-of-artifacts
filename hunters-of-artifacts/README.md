# Artefaktien Metsästäjät
**Artefaktien Metsästäjät** is a local multiplayer game where players compete to earn the most points by the end of the game. Inspired by the games *Afrikan Tähti* and *Mario Party*, the game combines unique items, events, and exploration to create a competitive experience. The game is made purely with python, and the information is saved to a local MariaDB database.

## Objective
The goal of the game is to have the **highest score** at the end. Points are earned by:
- Owning the most money
- Travelling the most distance
- Collecting artifacts
The player with the highest total score wins.

## Gameplay Overview
- Players travel between airports, accumulating kilometers.
- Traveling increases luck and unlocks rarer events.
- At airports, players can explore to gain money, items, and occasionally artifacts.
- Money can be used to travel as well as buy items once the mid-game shop opens.
- Items can be used to gain advantages, or in some cases, help steal artifacts from other players.
- Artifacts provide powerful buffs, motivating players to seek them out or steal them from others.

## Getting Started
- You need a [Python Interpreter](https://www.python.org/downloads/), as well as a database client like [MariaDB](https://mariadb.org/download/?t=mariadb&p=mariadb&r=12.0.2&os=windows&cpu=x86_64&pkg=msi&mirror=xtom_tal) to run this game.
- Open your SQL Client, and log in.
- Write the following lines:
  
  ```
  create database flight_game;
  use flight_game
  source path\to\dump.sql\
  ```
- Create a .env with the following information (remember to change the values to your own!):
  
  ```
  user=yourdbusername
  password=yourdbpassword
  ```
- Open a new terminal, and write the following lines:
  
  ```
  cd path\to\game\files\
  py -m pip install mysql-connector-python python-dotenv geopy
  py game.py
  ```
- Have fun!
  
# Notes
- If you are getting errors related to your database, try running the database fixer.
- Run the game in a terminal to have the previous rounds and turns be cleared. This ensures fairness and clearer display.
- You need to have an .env file in game's root directory. Here is what .env file should look like:
  
    ```
    user=root
    password=password
    ```
