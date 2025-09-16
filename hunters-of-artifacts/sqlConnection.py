import mysql.connector
import os
from dotenv import load_dotenv
load_dotenv()

# Connect to database
try:
    connection = mysql.connector.connect(
        host='127.0.0.1',
        port=3306,
        database="flight_game",
        user=os.getenv("user"),
        password=os.getenv("password"),
        autocommit=True
    )
    cursor = connection.cursor()
    print("Connection successful")
except mysql.connector.errors.ProgrammingError:
    print('Failed to connect to database, check .env | sql_connection')
    exit(0)