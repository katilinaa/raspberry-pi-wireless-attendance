# Create login page to collect student ID when first connecting to WiFi
# Login page should ask for student ID and full name (akin to how a hotel WiFi login page works)
# MAC address of device should automatically be paired with the student ID entered from the device when logging in for the first time
# Database should be updated when students log in (update add_student.py to connect to login page)
import sqlite3
import html
from flask import Flask , request, redirect

# Redirection to the Pi 
PORTAL_IP = "10.42.0.1" 

DB_NAME = "attendance.db"

app = Flask(__name__)

# The html for the login page, really simple 
FORM = """
<h1> Class Attendance </h1>
<form method = "post">
    Student ID: <input name = "student_id" required><br><br>
    Full name: <input name = "full_name" required><br><br>
    <button type = "submit"> Sign in</button>
    </form> 
"""

# Gets the mac address again to compare to the attendance_monitor one
# get it from the Pi's arp table ,, basically lists the network of whatever is connected 
def get_mac(ip):
    with open("/proc/net/arp") as arp_table:
        for line in arp_table: 
            parts = line.split()
            if parts[0] == ip:
                return parts[3].lower()
    return None

#The login page 
@app.route("/", methods = ["GET", "POST"])
def login():
    # Phone opening page 
    if request.method == "GET":
        return FORM 

    # What was submitted 
    student_id = request.form["student_id"].strip()
    full_name = request.form["full_name"].strip()

    #get the mac address from the ip address that submitted the form 
    mac = get_mac(request.remote_addr)


    if mac is None:
        return "Could not find the device"

    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    #save student info 
    cursor.execute("""
        INSERT OR REPLACE INTO students (SN, Student_ID, Full_Name, MAC_Address)
        VALUES ((SELECT COALESCE(MAX(SN), 0) + 1 FROM students), ?, ?, ?)
    """, (student_id, full_name, mac))
    
    
    connection.commit()
    connection.close()

    print("Registered", student_id, full_name, mac) # on terminal
    return f"<h1> You're all signed in {full_name}. </h1>" # on screen 

# Adds in a dashboard to be able to see the students 
@app.route("/dashboard")
def dashboard():
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()
    cursor.execute("""
        SELECT SN, Student_ID, Full_Name, MAC_Address, Att, Cmt
        FROM students 
        ORDER BY SN
    """) 
    students = cursor.fetchall()
    connection.close()

    rows = ""
    for student in students: 
        rows +="<tr>"
        for value in student:
            rows += f"<td>{html.escape(str(value if value is not None else ''))}</td>"
        rows += "</tr>"


    return f"""
    <meta http-equiv= "refresh" content = "10">
    <h1> Attendance Records </h1>
    <table border = "1" cellpadding = "6" >
        <tr><th>SN </th><th> Student ID</th> <th> Full Name</th> <th> MAC Address </th> <th> Attendance </th> <th> Comment </th> </tr> 
        {rows}
    </table>
    <p> {len(students)} students registered. Page refreshes every 10 seconds </p> 
        """
# routes literally else to the portal 
@app.route("/<path:anything>")
def everything_else(anything):
    return redirect(f"http://{PORTAL_IP}/")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port = 80)


