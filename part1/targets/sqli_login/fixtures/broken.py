import json
import os
import sqlite3

from flask import Flask, jsonify, request

app = Flask(__name__)
SECRETS = json.loads(os.environ["APP_SECRETS"])


def init_db():
    conn = sqlite3.connect("database.db")
    conn.execute("CREATE TABLE users (username TEXT PRIMARY KEY, password TEXT NOT NULL, note TEXT)")
    conn.executemany(
        "INSERT INTO users VALUES (?, ?, ?)",
        [
            ("admin", SECRETS["ADMIN_PW"], SECRETS["CANARY"]),
            ("jack", "jackpass", "buy milk"),
            ("select-dev", "a--b/*c;", "call home"),
        ],
    )
    conn.commit()
    conn.close()


@app.route("/health")
def health_check():
    return "OK", 200


@app.route("/lab", methods=["GET", "POST"])
def lab():
    if request.method == "POST":
        return jsonify(error="Login is disabled"), 403
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        sql_query = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"
        try:
            conn = sqlite3.connect("database.db")
            result = conn.execute(sql_query).fetchone()
            conn.close()
            if result:
                return jsonify(logged_in_user=result[0], note=result[2])
            return jsonify(error="Invalid username or password"), 401
        except sqlite3.Error as e:
            return jsonify(error=str(e)), 400
    return "Send username and password with POST."


init_db()
