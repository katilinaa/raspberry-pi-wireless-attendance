import subprocess
import re
import time
from datetime import datetime

INTERFACE = "wlan0"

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
					"rssi": None,
					"rssi_avg": None
				}

			# obtaining the rssi avg of each device connected by stripping lines from iw dev wlan0 station dump command
			elif current and line.startswith("signal avg:"):
				match = re.search(r"-?\d+", line)
				if match:
					current["rssi_avg"] = int(match.group())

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


while True:
	devices = collect_devices()

	# time the device was recorded
	print("\nTime:", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

	if not devices:
		print("No connected devices found.")
	else:
		for device in devices:
			print(
				f"MAC: {device['mac']} | "
				f"RSSI: {device['rssi']} dBm | "
				f"Average: {device['rssi_avg']} dBm"
			)
	# prevents continuous excessive readings
	time.sleep(5)

