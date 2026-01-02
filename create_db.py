import sqlite3

# connect (this creates tasks.db automatically)
conn = sqlite3.connect("tasks.db")

# create table
conn.execute("""
CREATE TABLE tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    task_date TEXT NOT NULL,
    done INTEGER DEFAULT 0
)
""")

conn.commit()
conn.close()

print("Database created successfully!")
