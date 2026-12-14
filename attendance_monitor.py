import sqlite3
import subprocess
import re
from datetime import datetime, timedelta

INTERFACE = "wlan0"
DB_NAME = "attendance.db"
RSSI_THRESHOLD = -60 #dBm

CLASS_START = "15:30"
GRACE_MINUTES = 1

def in_grace_period():
	start_time = datetime.strptime(CLASS_START, "%H:%M").time()
	class_start = datetime.combine(datetime.now().date(), start_time)
	return datetime.now() < class_start + timedelta(minutes = GRACE_MINUTES)

# subprocess that automatically obtains the MAC address, RSSI avg, and current RSSI of each device connected to AP
def collect_devices():
	try:
		result = subprocess.run(
			["iw", "dev", INTERFACE, "station", "dump"],
			capture_output=True,
			text=True,
			check=True
		)

		devices = []
		current = None

		for line in result.stdout.splitlines():
			line = line.strip()

			if line.startswith("Station "):
				if current:
					devices.append(current)

			# obtaining the MAC address of the connected device by stripping the lines from iw dev wlan0 station dump command
				mac = line.split()[1]
				current = {
					"mac": mac,
					"rssi": None
				}

			# obtaining the current rssi of each device connected by stripping lines from iw dev wlan0 station dump command
			elif current and line.startswith("signal:"):
				match = re.search(r"-?\d+", line)
				if match:
					current["rssi"] = int(match.group())

		if current:
			devices.append(current)

		return devices

	except subprocess.CalledProcessError as error:
		print("Could not read Wi-Fi stations:", error)
		return []

def update_attendance(devices):
	connection = sqlite3.connect(DB_NAME)
	cursor = connection.cursor()

	grace = in_grace_period()

	if grace:

		detected_devices = {
			device["mac"].lower(): device["rssi"]
			for device in devices
		}

		cursor.execute("""SELECT Student_ID, MAC_Address FROM students""")

		students = cursor.fetchall()

		for student_id, mac_address in students:
			mac = mac_address.lower()
			rssi = detected_devices.get(mac)

			if rssi is not None and rssi >= RSSI_THRESHOLD:
				attendance = "Present"
				comment = ""

			elif rssi is not None and rssi < RSSI_THRESHOLD:
				attendance = "Absent"
				comment = "Outside"

			elif grace:
				attendance = "Waiting"
				comment = "Grace Period"

			else:
				attendance = "Absent"
				comment = "Not Connected"

			cursor.execute("""
				UPDATE students
				SET Att = ?, Cmt = ?
				WHERE Student_ID = ?
			""", (attendance, comment, student_id))

			print(
				f"{student_id} | MAC: {mac} | "
				f"RSSI: {rssi} dBm | Attendance: {attendance} | Comment: {comment}"
			)

	else:
		print("Grace Period is over, attendance cannot be updated")

	connection.commit()
	connection.close()


if __name__ == "__main__":
	devices = collect_devices()

	# time the device was recorded
	print("\nAttendance update:", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

	if in_grace_period():
		print(f"Grace Period: class started at {CLASS_START}, students are absent after {GRACE_MINUTES} minutes")
	if not devices:
		print("No connected devices found.")

	update_attendance(devices)


