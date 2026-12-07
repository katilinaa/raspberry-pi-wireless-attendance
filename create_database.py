import sqlite3

connection = sqlite3.connect("attendance.db")
cursor = connection.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
	SN INTEGER UNIQUE,
	Student_ID TEXT PRIMARY KEY,
    Full_Name TEXT NOT NULL DEFAULT '',
	MAC_Address TEXT NOT NULL UNIQUE,
	Att TEXT DEFAULT 'No',
	Cmt TEXT DEFAULT ''
)
""")

connection.commit()
connection.close()

print("Students database table created successfully")
