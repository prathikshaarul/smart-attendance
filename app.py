from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
import sqlite3
from datetime import datetime

# Initialize Flask app
app = Flask(__name__)
app.secret_key = "timely_secret_key"


# ===================== DATABASE SETUP =====================
def init_db():
    conn = sqlite3.connect('timely.db')
    cursor = conn.cursor()

    # Create users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT,
            class TEXT,
            section TEXT,
            year INTEGER,
            phone TEXT
        )
    ''')

    # Create attendance table with timestamp
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            status TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    conn.commit()
    conn.close()


# Initialize database once
init_db()


# ===================== ROUTES =====================

# Home route
@app.route('/')
def home():
    return render_template('home.html')


# Login route
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        conn = sqlite3.connect('timely.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = cursor.fetchone()
        conn.close()

        if user:
            session['user'] = username
            flash(f'Welcome {username}! Login successful 🎉', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid credentials 😢 Please try again.', 'danger')
            return redirect(url_for('login'))

    return render_template('login.html')


# Register route
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        class_name = request.form.get('class')
        section = request.form.get('section')
        year = request.form.get('year')
        phone = request.form.get('phone')

        conn = sqlite3.connect('timely.db')
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO users (username, password, class, section, year, phone) VALUES (?, ?, ?, ?, ?, ?)",
                (username, password, class_name, section, year, phone)
            )
            conn.commit()
            flash("Account created successfully 🎉 You can now log in!", "success")
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash("Username already exists! Try a different one.", "danger")
        finally:
            conn.close()

    return render_template('register.html')


# Dashboard route
@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    username = session['user']

    conn = sqlite3.connect('timely.db')
    cursor = conn.cursor()
    cursor.execute("SELECT class, section, year, phone FROM users WHERE username=?", (username,))
    user_data = cursor.fetchone()
    conn.close()

    return render_template('dashboard.html', username=username, user_data=user_data)


# Punch In/Out route
@app.route('/punch', methods=['GET', 'POST'])
def punch():
    if 'user' not in session:
        flash("Please log in first!", "warning")
        return redirect(url_for('login'))

    username = session['user']

    if request.method == 'POST':
        status = request.form.get('status')  # 'In' or 'Out'
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        conn = sqlite3.connect('timely.db')
        cursor = conn.cursor()
        cursor.execute("INSERT INTO attendance (username, status, timestamp) VALUES (?, ?, ?)",
                       (username, status, timestamp))
        conn.commit()
        conn.close()

        flash(f"✅ Punch {status} recorded at {timestamp}", "success")
        return redirect(url_for('attendance'))

    return render_template('punch.html', username=username)


# View Attendance
@app.route('/attendance')
def attendance():
    if 'user' not in session:
        flash("Please log in to view attendance.", "warning")
        return redirect(url_for('login'))

    conn = sqlite3.connect('timely.db')
    cursor = conn.cursor()
    cursor.execute("SELECT username, status, timestamp FROM attendance ORDER BY timestamp DESC")
    records = cursor.fetchall()
    conn.close()

    return render_template('attendance.html', records=records)


# Reports page
@app.route('/reports')
def reports():
    if 'user' not in session:
        flash("Please log in to view reports.", "warning")
        return redirect(url_for('login'))

    conn = sqlite3.connect('timely.db')
    cursor = conn.cursor()
    cursor.execute('''
        SELECT username, 
               SUM(CASE WHEN status='In' THEN 1 ELSE 0 END) as ins,
               SUM(CASE WHEN status='Out' THEN 1 ELSE 0 END) as outs
        FROM attendance
        GROUP BY username
    ''')
    summary = cursor.fetchall()
    conn.close()

    return render_template('reports.html', summary=summary)


# Logout route
@app.route('/logout')
def logout():
    session.pop('user', None)
    flash('You have been logged out 👋', 'info')
    return redirect(url_for('home'))


# ===================== RUN APP =====================
if __name__ == '__main__':
    app.run(debug=True)
