from flask import Flask, render_template, request, redirect, session
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'secret123'

# ✅ DATABASE PATH FIX (IMPORTANT)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
db_path = os.path.join(BASE_DIR, "database.db")


# 🏠 HOME PAGE
@app.route('/')
def home():
    if 'user' not in session and 'admin' not in session:
        return redirect('/userlogin')

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM resources")
    resources = cursor.fetchall()

    cursor.execute("SELECT * FROM feedback")
    comments = cursor.fetchall()

    conn.close()

    return render_template('index.html', resources=resources, comments=comments)


# 🔐 ADMIN LOGIN
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM admin WHERE username=? AND password=?",
            (username, password)
        )

        admin = cursor.fetchone()
        conn.close()

        if admin:
            session['admin'] = True
            return redirect('/')
        else:
            return "Invalid admin login"

    return render_template('login.html')


# 👤 USER LOGIN
@app.route('/userlogin', methods=['GET', 'POST'])
def userlogin():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username, password)
        )
        user = cursor.fetchone()

        conn.close()

        if user:
            session['user'] = username
            return redirect('/')
        else:
            return "Invalid user login"

    return render_template('userlogin.html')


# 🧑 USER REGISTER
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (username, password)
        )

        conn.commit()
        conn.close()

        return redirect('/userlogin')

    return render_template('register.html')


# 🔓 LOGOUT
@app.route('/logout')
def logout():
    session.pop('admin', None)
    session.pop('user', None)
    return redirect('/userlogin')


# ➕ ADD RESOURCE
@app.route('/add', methods=['GET', 'POST'])
def add():
    if 'admin' not in session:
        return redirect('/login')

    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        link = request.form['link']

        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO resources (title, description, link) VALUES (?, ?, ?)",
            (title, description, link)
        )

        conn.commit()
        conn.close()

        return redirect('/')

    return render_template('add.html')


# ❌ DELETE RESOURCE
@app.route('/delete/<int:id>')
def delete(id):
    if 'admin' not in session:
        return redirect('/login')

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("DELETE FROM resources WHERE id=?", (id,))

    conn.commit()
    conn.close()

    return redirect('/')


# ✏️ EDIT RESOURCE
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):
    if 'admin' not in session:
        return redirect('/login')

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        link = request.form['link']

        cursor.execute(
            "UPDATE resources SET title=?, description=?, link=? WHERE id=?",
            (title, description, link, id)
        )

        conn.commit()
        conn.close()

        return redirect('/')

    cursor.execute("SELECT * FROM resources WHERE id=?", (id,))
    resource = cursor.fetchone()

    conn.close()

    return render_template('edit.html', resource=resource)


# 🔑 FORGOT PASSWORD
@app.route('/forgot', methods=['GET', 'POST'])
def forgot():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute("UPDATE users SET password=? WHERE username=?", (password, username))
        conn.commit()
        conn.close()

        return redirect('/userlogin')

    return render_template('forgot.html')


# ⭐ RATE
@app.route('/rate/<int:id>/<int:value>')
def rate(id, value):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("SELECT rating, votes FROM resources WHERE id=?", (id,))
    data = cursor.fetchone()

    total_rating = data[0] * data[1]
    new_votes = data[1] + 1
    new_rating = (total_rating + value) / new_votes

    cursor.execute(
        "UPDATE resources SET rating=?, votes=? WHERE id=?",
        (new_rating, new_votes, id)
    )

    conn.commit()
    conn.close()

    return redirect('/')


# 👍 LIKE
@app.route('/like/<int:id>')
def like(id):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("UPDATE resources SET likes = likes + 1 WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect('/')


# 💬 COMMENT
@app.route('/comment/<int:id>', methods=['POST'])
def comment(id):
    comment = request.form['comment']

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO feedback (resource_id, comment) VALUES (?, ?)",
        (id, comment)
    )

    conn.commit()
    conn.close()

    return redirect('/')


# 🔐 ADMIN FORGOT
@app.route('/admin_forgot', methods=['GET', 'POST'])
def admin_forgot():
    if request.method == 'POST':
        username = request.form['username']
        new_password = request.form['password']

        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute(
            "UPDATE admin SET password=? WHERE username=?",
            (new_password, username)
        )

        conn.commit()
        conn.close()

        return redirect('/login')

    return render_template('admin_forgot.html')


# 🚀 RUN
if __name__ == '__main__':
    app.run()