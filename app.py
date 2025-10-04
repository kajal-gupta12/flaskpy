from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

# Initialize Database
def init_db():
    conn = sqlite3.connect('database.db')
    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL
        )
    """)
    conn.close()

# Reset IDs so they start from 1
def reset_ids():
    conn = sqlite3.connect('database.db')
    cur = conn.cursor()

    # Create a temporary table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS temp_students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT NOT NULL
    )
    """)

    # Copy data ordered by old IDs into temporary table
    cur.execute("INSERT INTO temp_students (name, email) SELECT name, email FROM students ORDER BY id ASC")

    # Drop old table and rename temporary table
    cur.execute("DROP TABLE students")
    cur.execute("ALTER TABLE temp_students RENAME TO students")

    conn.commit()
    conn.close()

init_db()

# Home — View Students
@app.route('/')
def index():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("SELECT * FROM students ORDER BY id ASC")
    rows = cur.fetchall()
    conn.close()
    return render_template("index.html", rows=rows)

# Add Student
@app.route('/add', methods=['GET', 'POST'])
def add_student():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        conn = sqlite3.connect('database.db')
        cur = conn.cursor()
        cur.execute("INSERT INTO students (name, email) VALUES (?, ?)", (name, email))
        conn.commit()
        conn.close()

        reset_ids()  # Reset IDs after adding
        return redirect('/')
    return render_template("add.html")

# Update Student
@app.route('/update/<int:id>', methods=['GET', 'POST'])
def update_student(id):
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        cur.execute("UPDATE students SET name=?, email=? WHERE id=?", (name, email, id))
        conn.commit()
        conn.close()
        return redirect('/')

    cur.execute("SELECT * FROM students WHERE id=?", (id,))
    row = cur.fetchone()
    conn.close()
    return render_template("update.html", row=row)

# Delete Student
@app.route('/delete/<int:id>')
def delete_student(id):
    conn = sqlite3.connect('database.db')
    cur = conn.cursor()
    cur.execute("DELETE FROM students WHERE id=?", (id,))
    conn.commit()
    conn.close()

    reset_ids()  # Reset IDs after deletion
    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)
