import os
import sqlite3
import time
from flask import Flask, request, redirect, render_template_string

app = Flask(__name__)

HTML = """
<!doctype html>
<html lang="vi">
<head><meta charset="utf-8"><title>De 03 - Bui Quang Hieu</title></head>
<body style="font-family:sans-serif; max-width:520px; margin:40px auto;">
  <h2>De 03 - Quan ly User</h2>
<p>Sinh vien: <b>Bui Quang Hieu - DH52300181 - Ca 2</b> | DB: <b>{{ db_type }}</b></p>
  <form method="post" action="/add" style="margin-bottom:16px;">
    <input name="name" placeholder="Nhap ten user..." required>
    <button type="submit">Them user</button>
  </form>
  <ul>
    {% for u in users %}
      <li>#{{ u[0] }} - {{ u[1] }}</li>
    {% else %}
      <li>Chua co user nao.</li>
    {% endfor %}
  </ul>
</body>
</html>
"""

def is_mysql():
    return bool(os.getenv("DB_HOST"))

def get_conn():
    if is_mysql():
        import pymysql
        return pymysql.connect(
            host=os.getenv("DB_HOST"),
            port=int(os.getenv("DB_PORT", "3306")),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", "123456"),
            database=os.getenv("DB_NAME", "de03db"),
            autocommit=True,
        )
    return sqlite3.connect("users.db")

def init_db():
    for _ in range(15):
        try:
            conn = get_conn()
            cur = conn.cursor()
            if is_mysql():
                cur.execute("CREATE TABLE IF NOT EXISTS `user` (id INT AUTO_INCREMENT PRIMARY KEY, name VARCHAR(100) NOT NULL)")
            else:
                cur.execute("CREATE TABLE IF NOT EXISTS `user` (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL)")
                conn.commit()
            cur.close()
            conn.close()
            return
        except Exception:
            time.sleep(2)

@app.route("/")
def index():
    init_db()
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id, name FROM `user` ORDER BY id DESC")
    users = cur.fetchall()
    cur.close()
    conn.close()
    return render_template_string(HTML, users=users, db_type="MySQL" if is_mysql() else "SQLite")

@app.route("/add", methods=["POST"])
def add_user():
    name = request.form.get("name", "").strip()
    if name:
        init_db()
        conn = get_conn()
        cur = conn.cursor()
        if is_mysql():
            cur.execute("INSERT INTO `user` (name) VALUES (%s)", (name,))
        else:
            cur.execute("INSERT INTO `user` (name) VALUES (?)", (name,))
            conn.commit()
        cur.close()
        conn.close()
    return redirect("/")

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))