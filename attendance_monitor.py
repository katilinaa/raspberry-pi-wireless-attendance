import sqlite3
import subprocess
import re
from datetime import datetime, timedelta

INTERFACE = "wlan0"
DB_NAME = "attendance.db"
RSSI_THRESHOLD = -60 #dBm

CLASS_START = "17:30"
GRACE_MINUTES = 15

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
		cursor.execute("UPDATE students SET Att = 'Waiting', Cmt = 'Grace Period'")
	else: 
		cursor.execute("UPDATE students SET Att = 'Absent', Cmt = 'Not Connected'")

	for device in devices:
		mac = device["mac"].lower()
		rssi = device["rssi"]

		cursor.execute(
			"SELECT Student_ID FROM students WHERE MAC_Address = ?", (mac,)
		)

		student = cursor.fetchone()

		if not student: 
			print(f"Unregistered Device")
			continue
		
		student_id = student[0]

		if rssi is not None and rssi >= RSSI_THRESHOLD:
			attendance = "Present"
			comment = ""

		elif grace: 
			attendance = "Waiting"
			comment = "Grace Period"

		elif rssi is not None and rssi < RSSI_THRESHOLD:
			attendance = "Absent"
			comment = "Outside"

		else:
			attendance = "Absent"
			comment = ""

		cursor.execute("""
			UPDATE students
			SET Att = ?, Cmt = ?
			WHERE Student_ID = ?
		""", (attendance, comment, student_id))

		print(
			f"{student_id} | MAC: {mac} | "
			f"RSSI: {rssi} dBm | Attendance: {attendance} | Comment: {comment}"
		)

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


