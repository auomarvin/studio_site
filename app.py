from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3, smtplib, ssl, os
from werkzeug.security import generate_password_hash, check_password_hash
from itsdangerous import URLSafeTimedSerializer

app = Flask(__name__)
app.secret_key = "my_secret_key_123"

# Email 設定 (讀環境變數，部署時請設定)
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 465
EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS", "example@gmail.com")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD", "app_password")

# Token
s = URLSafeTimedSerializer(app.secret_key)

# 初始化 DB
def init_db():
    conn = sqlite3.connect("studio.db")
    cur = conn.cursor()
    cur.execute('''CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL)''')
    cur.execute('''CREATE TABLE IF NOT EXISTS portfolio (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    description TEXT,
                    image TEXT)''')
    cur.execute('''CREATE TABLE IF NOT EXISTS contact (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT,
                    email TEXT,
                    message TEXT)''')
    conn.commit()
    conn.close()

# ---------------- Routes ----------------
@app.route('/')
def home():
    return render_template("index.html")

@app.route('/portfolio')
def portfolio():
    conn = sqlite3.connect("studio.db")
    cur = conn.cursor()
    cur.execute("SELECT * FROM portfolio")
    projects = cur.fetchall()
    conn.close()
    return render_template("portfolio.html", projects=projects)

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        message = request.form['message']
        conn = sqlite3.connect("studio.db")
        cur = conn.cursor()
        cur.execute("INSERT INTO contact (name, email, message) VALUES (?, ?, ?)", (name, email, message))
        conn.commit()
        conn.close()
        return redirect('/')
    return render_template("contact.html")

# 登入
@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = sqlite3.connect("studio.db")
        cur = conn.cursor()
        cur.execute("SELECT password FROM users WHERE username=?", (username,))
        user = cur.fetchone()
        conn.close()
        if user and check_password_hash(user[0], password):
            session['logged_in'] = True
            session['username'] = username
            return redirect(url_for('admin'))
        else:
            return render_template("login.html", error="帳號或密碼錯誤")
    return render_template("login.html")

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# 註冊
@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        email = request.form['email']
        conn = sqlite3.connect("studio.db")
        cur = conn.cursor()
        cur.execute("SELECT id FROM users WHERE username=? OR email=?", (username,email))
        existing = cur.fetchone()
        if existing:
            conn.close()
            return render_template("register.html", error="帳號或Email已存在")
        hashed_pw = generate_password_hash(password)
        cur.execute("INSERT INTO users (username, password, email) VALUES (?, ?, ?)", (username, hashed_pw, email))
        conn.commit()
        conn.close()
        return redirect(url_for('login'))
    return render_template("register.html")

# 忘記密碼 - 請求
@app.route('/reset_request', methods=['GET','POST'])
def reset_request():
    if request.method == 'POST':
        email = request.form['email']
        conn = sqlite3.connect("studio.db")
        cur = conn.cursor()
        cur.execute("SELECT username FROM users WHERE email=?", (email,))
        user = cur.fetchone()
        conn.close()
        if user:
            token = s.dumps(email, salt="reset-password")
            reset_url = url_for("reset_password_token", token=token, _external=True)
            send_email(email, "密碼重設連結", f"請點擊以下連結重設密碼 (30 分鐘內有效):\n{reset_url}")
            flash("📩 重設連結已寄到你的 Email", "info")
            return redirect(url_for('login'))
        else:
            return render_template("reset_request.html", error="找不到此 Email")
    return render_template("reset_request.html")

# 忘記密碼 - 重設
@app.route('/reset_password/<token>', methods=['GET','POST'])
def reset_password_token(token):
    try:
        email = s.loads(token, salt="reset-password", max_age=1800)
    except Exception:
        return "重設連結已失效或不正確"
    if request.method == 'POST':
        new_password = request.form['password']
        hashed_pw = generate_password_hash(new_password)
        conn = sqlite3.connect("studio.db")
        cur = conn.cursor()
        cur.execute("UPDATE users SET password=? WHERE email=?", (hashed_pw, email))
        conn.commit()
        conn.close()
        flash("✅ 密碼已更新，請重新登入", "success")
        return redirect(url_for('login'))
    return render_template("reset_password_email.html")

# 後台 (簡化)
@app.route('/admin')
def admin():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    conn = sqlite3.connect("studio.db")
    cur = conn.cursor()
    cur.execute("SELECT * FROM portfolio")
    projects = cur.fetchall()
    conn.close()
    return render_template("admin.html", projects=projects, username=session.get("username"))

# 發送郵件
def send_email(to_email, subject, body):
    context = ssl.create_default_context()
    with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT, context=context) as server:
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        msg = f"Subject: {subject}\n\n{body}"
        server.sendmail(EMAIL_ADDRESS, to_email, msg)

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
