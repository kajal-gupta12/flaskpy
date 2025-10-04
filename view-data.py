import sqlite3

def reset_ids():
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    
    cur.execute("""
    CREATE TABLE IF NOT EXISTS temp_students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT NOT NULL
    )
    """)


    cur.execute("INSERT INTO temp_students (name, email) SELECT name, email FROM students ORDER BY id ASC")

    
    cur.execute("DROP TABLE IF EXISTS students")


    cur.execute("ALTER TABLE temp_students RENAME TO students")

    conn.commit()
    conn.close()


def view_all_data():
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    try:
        
        reset_ids()

        
        cur.execute("PRAGMA table_info(students)")
        columns = [col[1] for col in cur.fetchall()]

        
        cur.execute("SELECT * FROM students ORDER BY id ASC")
        rows = cur.fetchall()

        if not rows:
            print("No records found in the database.")
            return

    
        print(f"{' | '.join(columns)}")
        print("-" * 50)

        
        for row in rows:
            print(" | ".join(str(item) for item in row))

    except sqlite3.Error as e:
        print("Error:", e)

    finally:
        conn.close()


if __name__ == "__main__":
    view_all_data()