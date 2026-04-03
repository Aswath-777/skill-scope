import sqlite3

DB_FILE = 'courses.db'

conn = sqlite3.connect(DB_FILE)
c = conn.cursor()

# Users table
c.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    username TEXT,
    password TEXT,
    role TEXT
)
''')

# Courses table
c.execute('''
CREATE TABLE IF NOT EXISTS courses (
    id INTEGER PRIMARY KEY,
    title TEXT,
    url TEXT,
    platform TEXT,
    image_url TEXT
)
''')

# User-Courses table
c.execute('''
CREATE TABLE IF NOT EXISTS user_courses (
    id INTEGER PRIMARY KEY,
    user_id INTEGER,
    course_id INTEGER,
    progress INTEGER DEFAULT 0,
    FOREIGN KEY(user_id) REFERENCES users(id),
    FOREIGN KEY(course_id) REFERENCES courses(id)
)
''')

# Add default admin if not exists
c.execute("SELECT * FROM users WHERE username='admin'")
if not c.fetchone():
    c.execute("INSERT INTO users (username, password, role) VALUES ('admin','admin','admin')")

conn.commit()
conn.close()
print("Database and tables created successfully!")
