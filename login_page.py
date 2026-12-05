# Create login page to collect student ID when first connecting to WiFi
# Login page should ask for student ID and full name (akin to how a hotel WiFi login page works)
# MAC address of device should automatically be paired with the student ID entered from the device when logging in for the first time
# Database should be updated when students log in (update add_student.py to connect to login page)
from datetime import datetime, time, deltatime
import sqlite3
from getmac import get_mac_address as gma

# Implement a grace period of 15 minutes for students to log in after connecting to WiFi, after which they will be unable log in
if datetime.now() - datetime.now() > timedelta(minutes=15):
    print("You have exceeded the 15-minute grace period for logging in. Please contact the administrator.")
    exit()

# Check for if the student stays connected for 5 minutes before marking them present

for i in range(15):  # 15 iterations of 20 seconds = 5 minutes
    # Check if the student is still connected to the WiFi
    # This can be done by checking the MAC address of the device against the list of connected devices on the WiFi network
    # If the MAC address is still present in the list of connected devices, the student is still connected
    # If the MAC address is not present in the list of connected devices, the student has disconnected and will not be marked present
    if gma() not in get_connected_devices():  # Assuming get_connected_devices() returns a list of MAC addresses of connected devices
        print("You have disconnected from the WiFi before the 5-minute mark. You will not be marked present.")
        exit()
    time.sleep(20)  # Wait for 20 seconds before checking again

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
