from flask import Flask, render_template, request, redirect
import sqlite3
from datetime import date
import math
import webbrowser
app = Flask(__name__)  

def get_total_classes():
    conn = sqlite3.connect("attendance.db")
    c = conn.cursor()
    c.execute("SELECT total_classes FROM settings LIMIT 1")
    total_classes = c.fetchone()[0]
    conn.close()
    return total_classes

def update_total_classes(new_total):
    conn = sqlite3.connect("attendance.db")
    c = conn.cursor()
    c.execute("UPDATE settings SET total_classes = ? WHERE id = 1", (new_total,))
    conn.commit()
    conn.close()

def get_students():
    conn = sqlite3.connect("attendance.db")
    c = conn.cursor()
    c.execute("SELECT id, name FROM students")
    students = c.fetchall()
    conn.close()
    return students

def days_to_target(total_classes, attended_classes, target_percentage):
    target_fraction = target_percentage / 100
    if attended_classes / total_classes >= target_fraction:
        return 0
    return max(0, math.ceil(((target_fraction * total_classes) - attended_classes) / (1 - target_fraction)))

def get_attendance_report():
    total_classes = get_total_classes()
    conn = sqlite3.connect("attendance.db")
    c = conn.cursor()
    c.execute("""
        SELECT s.id, s.name,
               SUM(CASE WHEN a.status = 'present' THEN 1 ELSE 0 END) as present_days
        FROM students s
        LEFT JOIN attendance a ON s.id = a.student_id
        GROUP BY s.id
    """)
    rows = c.fetchall()
    conn.close()

    report = []
    for student_id, name, present_days in rows:
        present_days = present_days or 0
        percentage = round((present_days / total_classes) * 100, 2) if total_classes > 0 else 0

        days_for_65 = days_to_target(total_classes, present_days, 65)
        days_for_75 = days_to_target(total_classes, present_days, 75)

        status = ""
        if percentage < 65:
            status = "⚠ Below 65%"
        elif percentage < 75:
            status = "⚠ Below 75%"

        report.append((student_id, name, present_days, total_classes, percentage, status, days_for_65, days_for_75))
    return report

def get_monthly_breakdown(student_id):
    conn = sqlite3.connect("attendance.db")
    c = conn.cursor()
    c.execute("""
        SELECT strftime('%Y-%m', date) as month,
               SUM(CASE WHEN status = 'present' THEN 1 ELSE 0 END) as present_days,
               COUNT(id) as total_days
        FROM attendance
        WHERE student_id = ?
        GROUP BY month
        ORDER BY month
    """, (student_id,))
    rows = c.fetchall()
    conn.close()

    breakdown = []
    for month, present_days, total_days in rows:
        percentage = round((present_days / total_days) * 100, 2) if total_days > 0 else 0
        breakdown.append((month, present_days, total_days, percentage))
    return breakdown

@app.route("/", methods=["GET", "POST"])
def mark_attendance():
    if request.method == "POST":
        attendance_data = request.form
        today = date.today().isoformat()

        conn = sqlite3.connect("attendance.db")
        c = conn.cursor()
        for student_id, status in attendance_data.items():
            c.execute("INSERT INTO attendance (student_id, date, status) VALUES (?, ?, ?)",
                      (student_id, today, status))
        conn.commit()
        conn.close()
        return redirect("/report")

    students = get_students()
    return render_template("attendance.html", students=students)

@app.route("/report")
def attendance_report():
    report = get_attendance_report()
    total_classes = get_total_classes()
    return render_template("report.html", report=report, total_classes=total_classes)

@app.route("/student/<int:student_id>")
def student_monthly_report(student_id):
    breakdown = get_monthly_breakdown(student_id)
    conn = sqlite3.connect("attendance.db")
    c = conn.cursor()
    c.execute("SELECT name FROM students WHERE id = ?", (student_id,))
    student_name = c.fetchone()[0]
    conn.close()
    return render_template("student_report.html", breakdown=breakdown, student_name=student_name)

@app.route("/set_total_classes", methods=["POST"])
def set_total_classes():
    new_total = int(request.form["total_classes"])
    update_total_classes(new_total)
    return redirect("/report")

if __name__ == "__main__":
    webbrowser.open("http://127.0.1:5000/")
    app.run(debug=True)