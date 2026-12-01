import sqlite3
import subprocess

connection = sqlite3.connect("attendance.db")
cursor = connection.cursor()

student_id = "TEST002"

result = subprocess.run(
	["iw", "dev", "wlan0", "station", "dump"],
	capture_output=True,
	text=True
)

mac_addresses = []

# obtaining MAC address by splitting lines from iw dev wlan0 station dump command
for line in result.stdout.splitlines():
	if line.startswith("Station "):
		mac = line.split()[1]
		mac_addresses.append(mac)

if not mac_addresses:
	print ("No connected devices found.")

else:
	mac_address = mac_addresses[0]

	cursor.execute("""
		INSERT INTO students(SN, Student_ID, MAC_Address)
		VALUES (
			(SELECT COALESCE (MAX(SN), 0) + 1 FROM students),
			?, ?
		)
	""", (student_id, mac_address))

	connection.commit()
	print("Student registered successfully")
	print("Student ID:", student_id)
	print("MAC Address:", mac_address)

connection.close()
