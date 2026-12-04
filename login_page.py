# Create login page to collect student ID when first connecting to WiFi
# Login page should ask for student ID and full name (akin to how a hotel WiFi login page works)
# MAC address of device should automatically be paired with the student ID entered from the device when logging in for the first time
# Database should be updated when students log in (update add_student.py to connect to login page)
from datetime import datetime
import sqlite3
from getmac import get_mac_address as gma


# Ask for student ID and full name
user_id = input("Enter your student ID: ")
full_name = input("Enter your full name: ")

# Get MAC address of the device
mac_address = gma()

# Get current timestamp
timestamp = datetime.now()

# Store the login information in a database
connection = sqlite3.connect("attendance.db")
cursor = connection.cursor()

# Create table if it doesn't exist
cursor.execute('''
CREATE TABLE IF NOT EXISTS logins (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id TEXT NOT NULL,
    full_name TEXT NOT NULL,
    mac_address TEXT NOT NULL,
    timestamp DATETIME NOT NULL
)''')

# Insert the login information into the database
cursor.execute('''
INSERT INTO logins (student_id, full_name, mac_address, timestamp)
VALUES (?, ?, ?, ?)''', (user_id, full_name, mac_address, timestamp))

# Commit the changes and close the connection
connection.commit()
connection.close()