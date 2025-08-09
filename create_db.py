import sqlite3

conn = sqlite3.connect("attendance.db")
c = conn.cursor()

# Students table
c.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL
)
""")

# Attendance table
c.execute("""
CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    date TEXT,
    status TEXT,
    FOREIGN KEY(student_id) REFERENCES students(id)
)
""")

# Settings table for total classes
c.execute("""
CREATE TABLE IF NOT EXISTS settings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    total_classes INTEGER
)
""")

# Add default total_classes (can be changed later)
c.execute("INSERT INTO settings (total_classes) VALUES (27)")

# Example students
c.executemany("INSERT INTO students (name) VALUES (?)", [
    ("Asha",), ("Rahul",), ("Meena",), ("Vikram",)
])

conn.commit()
conn.close()
print("Database created with sample students and default total_classes=27.")