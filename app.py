from flask import Flask, render_template, request, redirect, session, flash
import sqlite3
import os
from chatbot import chatbot_bp
from scraper import scrape_courses  # Import your scraper module

app = Flask(__name__)
app.secret_key = 'secret123'
DB_FILE = 'courses.db'

app.register_blueprint(chatbot_bp)

def get_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    conn = get_db()
    search = request.args.get('search', '')
    platform = request.args.get('platform', '')

    query = "SELECT * FROM courses WHERE 1=1"
    params = []

    if search:
        query += " AND title LIKE ?"
        params.append(f"%{search}%")
    if platform:
        query += " AND platform=?"
        params.append(platform)

    courses = conn.execute(query, params).fetchall()
    platforms = conn.execute("SELECT DISTINCT platform FROM courses").fetchall()

    return render_template('index.html', courses=courses, platforms=platforms,
                           search=search, selected_platform=platform)

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method=='POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_db()
        user = conn.execute('SELECT * FROM users WHERE username=? AND password=?',
                            (username,password)).fetchone()
        if user:
            session['user'] = username
            session['role'] = user['role']
            session['user_id'] = user['id']
            if user['role']=='admin':
                return redirect('/admin')
            return redirect('/account')
        else:
            return "Invalid credentials"
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method=='POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_db()
        conn.execute("INSERT INTO users (username,password,role) VALUES (?,?,?)",
                     (username,password,'user'))
        conn.commit()
        return redirect('/login')
    return render_template('register.html')

@app.route('/account', methods=['GET','POST'])
def account():
    if 'user' not in session:
        return redirect('/login')
    user_id = session['user_id']
    conn = get_db()

    if request.method=='POST':
        course_id = request.form['course_id']
        progress = int(request.form['progress'])
        exists = conn.execute("SELECT * FROM user_courses WHERE user_id=? AND course_id=?",
                              (user_id, course_id)).fetchone()
        if exists:
            conn.execute("UPDATE user_courses SET progress=? WHERE id=?",
                         (progress, exists['id']))
        else:
            conn.execute("INSERT INTO user_courses (user_id, course_id, progress) VALUES (?,?,?)",
                         (user_id, course_id, progress))
        conn.commit()

    user_courses = conn.execute('''
        SELECT uc.progress, c.* FROM user_courses uc
        JOIN courses c ON uc.course_id=c.id
        WHERE uc.user_id=?
    ''', (user_id,)).fetchall()

    suggested_courses = conn.execute('''
        SELECT * FROM courses
        WHERE id NOT IN (
            SELECT course_id FROM user_courses WHERE user_id=?
        )
    ''', (user_id,)).fetchall()

    return render_template('account.html', user_courses=user_courses, suggested_courses=suggested_courses)

@app.route('/admin', methods=['GET','POST'])
def admin():
    if 'role' not in session or session['role'] != 'admin':
        return redirect('/login')
    conn = get_db()

    if request.method=='POST' and 'title' in request.form:
        title = request.form['title']
        url = request.form['url']
        platform = request.form['platform']
        image_url = request.form['image_url']
        conn.execute("INSERT INTO courses (title,url,platform,image_url) VALUES (?,?,?,?)",
                     (title,url,platform,image_url))
        conn.commit()
        flash("Course added successfully!")

    user_count = conn.execute("SELECT COUNT(*) AS total FROM users WHERE role='user'").fetchone()['total']
    course_count = conn.execute("SELECT COUNT(*) AS total FROM courses").fetchone()['total']
    courses = conn.execute('SELECT * FROM courses').fetchall()

    return render_template('admin.html', courses=courses, user_count=user_count, course_count=course_count)

# ---------- New Route: Admin Scraper ----------
@app.route('/admin/scrape', methods=['GET'])
def scrape():
    if 'role' not in session or session['role'] != 'admin':
        return redirect('/login')

    courses = scrape_courses()
    flash(f"{len(courses)} new courses scraped and added successfully!")
    return redirect('/admin')
# ---------------------------------------------

if __name__ == '__main__':
    print(">>> Flask app is starting...")
    app.run(debug=True, host="127.0.0.1", port=5000)
